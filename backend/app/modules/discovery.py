from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field, create_model
from sqlalchemy import func, select

from app.audit import record
from app.core.permissions import Workspace, lock_workspace, require
from app.database.base import Base, serialize


class DiscoveryInput(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


@dataclass
class Resource:
    path: str
    label: str
    model: type[Base]
    schema: type[DiscoveryInput]
    group: str
    hierarchy_field: str | None = None


resources: dict[str, Resource] = {}


def register(resource):
    resources[resource.path] = resource
    return resource


def get_row(work, spec, row_id):
    row = work.session.scalar(
        select(spec.model).where(
            spec.model.tenant_id == work.tenant_id,
            spec.model.id == row_id,
            spec.model.archived.is_(False),
        )
    )
    if row is None:
        raise HTTPException(404, "Discovery record not found")
    return row


def validate_links(work, spec, values, row_id=None):
    for key, field in spec.schema.model_fields.items():
        reference = (field.json_schema_extra or {}).get("resource")
        value = values.get(key)
        if reference and value is not None:
            target = resources[reference]
            get_row(work, target, value)
    if spec.hierarchy_field:
        parent_id = values.get(spec.hierarchy_field)
        visited = set()
        while parent_id:
            if parent_id == row_id or parent_id in visited:
                raise HTTPException(422, "The reporting hierarchy cannot contain a cycle")
            visited.add(parent_id)
            parent = get_row(work, spec, parent_id)
            parent_id = getattr(parent, spec.hierarchy_field)


def facts(values, source="admin_entry"):
    now = None if source == "unknown" else datetime.now(timezone.utc).isoformat()
    return {
        key: {
            "source_provenance": source,
            "verification_state": "unknown",
            "owner_id": None,
            "last_observed_at": now,
            "approval_status": "pending",
            "confidence": None,
        }
        for key in values
    }


def create_record(work, spec, body, source="admin_entry"):
    values = body.model_dump()
    validate_links(work, spec, values)
    row = spec.model(tenant_id=work.tenant_id, **values, fact_metadata=facts(values, source))
    work.session.add(row)
    work.session.flush()
    record(work.session, work.user.id, work.tenant_id, "discovery.created", spec.path, row.id)
    return row


def resource_router():
    router = APIRouter(prefix="/api/tenants/{tenant_id}", tags=["discovery"])

    @router.get("/inventory-schema")
    def inventory_schema(work: Annotated[Workspace, Depends(require("inventory:read"))]):
        return [
            {
                "path": s.path,
                "label": s.label,
                "group": s.group,
                "hierarchy_field": s.hierarchy_field,
                "schema": s.schema.model_json_schema(),
            }
            for s in resources.values()
        ]

    def install(spec):
        update_schema = create_model(
            spec.schema.__name__ + "Update", __base__=spec.schema, revision=(int, Field(ge=1))
        )

        @router.get("/" + spec.path)
        def listing(
            work: Annotated[Workspace, Depends(require("inventory:read"))],
            limit: int = Query(default=50, ge=1, le=200),
            offset: int = Query(default=0, ge=0),
            search: str = Query(default="", max_length=200),
        ):
            model = spec.model
            clauses = [model.tenant_id == work.tenant_id, model.archived.is_(False)]
            if search and hasattr(model, "name"):
                clauses.append(model.name.ilike("%" + search + "%"))
            total = work.session.scalar(select(func.count()).select_from(model).where(*clauses))
            rows = work.session.scalars(
                select(model)
                .where(*clauses)
                .order_by(model.created_at, model.id)
                .limit(limit)
                .offset(offset)
            ).all()
            labels = {}
            for key, field in spec.schema.model_fields.items():
                reference = (field.json_schema_extra or {}).get("resource")
                if not reference:
                    continue
                target = resources[reference].model
                ids = {getattr(row, key) for row in rows if getattr(row, key) is not None}
                if ids:
                    name = getattr(target, "name", getattr(target, "external_subject", target.id))
                    labels.update(
                        {
                            str(row.id): str(row.label)
                            for row in work.session.execute(
                                select(target.id, name.label("label")).where(
                                    target.tenant_id == work.tenant_id, target.id.in_(ids)
                                )
                            )
                        }
                    )
            return {
                "items": [serialize(row) for row in rows],
                "total": total,
                "reference_labels": labels,
            }

        @router.post("/" + spec.path, status_code=201)
        def creating(
            body: spec.schema, work: Annotated[Workspace, Depends(require("inventory:write"))]
        ):
            lock_workspace(work)
            return serialize(create_record(work, spec, body))

        @router.get("/" + spec.path + "/{row_id}")
        def detail(row_id: UUID, work: Annotated[Workspace, Depends(require("inventory:read"))]):
            return serialize(get_row(work, spec, row_id))

        @router.put("/" + spec.path + "/{row_id}")
        def updating(
            row_id: UUID,
            body: update_schema,
            work: Annotated[Workspace, Depends(require("inventory:write"))],
        ):
            lock_workspace(work)
            row = get_row(work, spec, row_id)
            if row.revision != body.revision:
                raise HTTPException(409, "This record changed. Reload before saving.")
            values = body.model_dump(exclude={"revision"})
            validate_links(work, spec, values, row_id)
            metadata = dict(row.fact_metadata)
            changed = False
            for key, value in values.items():
                if getattr(row, key) != value:
                    changed = True
                    setattr(row, key, value)
                    metadata[key] = dict(
                        facts({key: value})[key], owner_id=metadata.get(key, {}).get("owner_id")
                    )
            if changed:
                row.approval_status = "pending"
                row.fact_metadata = metadata
                row.revision += 1
                record(
                    work.session,
                    work.user.id,
                    work.tenant_id,
                    "discovery.updated",
                    spec.path,
                    row.id,
                )
            work.session.flush()
            return serialize(row)

        @router.delete("/" + spec.path + "/{row_id}")
        def archiving(
            row_id: UUID,
            work: Annotated[Workspace, Depends(require("inventory:write"))],
            revision: int = Query(ge=1),
        ):
            lock_workspace(work)
            row = get_row(work, spec, row_id)
            if row.revision != revision:
                raise HTTPException(409, "This record changed. Reload before archiving.")
            for other in resources.values():
                for key, field in other.schema.model_fields.items():
                    if (field.json_schema_extra or {}).get("resource") == spec.path:
                        linked = work.session.scalar(
                            select(other.model.id)
                            .where(
                                other.model.tenant_id == work.tenant_id,
                                other.model.archived.is_(False),
                                getattr(other.model, key) == row_id,
                            )
                            .limit(1)
                        )
                        if linked:
                            raise HTTPException(
                                409,
                                "Reassign or archive linked "
                                + other.label.lower()
                                + " before archiving this record.",
                            )
            row.archived = True
            row.revision += 1
            record(
                work.session, work.user.id, work.tenant_id, "discovery.archived", spec.path, row.id
            )
            work.session.flush()
            return serialize(row)

    for spec in resources.values():
        install(spec)
    return router
