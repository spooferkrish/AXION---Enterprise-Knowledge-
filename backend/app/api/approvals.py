from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import func, literal, select, union_all

from app.audit import record
from app.core.permissions import Workspace, lock_workspace, require
from app.database.base import serialize
from app.modules.discovery import facts, get_row, resources
from app.modules.tenants.models import Tenant
from app.modules.tenants.schemas import CompanyInput

router = APIRouter(prefix="/api/tenants/{tenant_id}", tags=["approvals"])


def review_record(work, kind, row_id):
    if kind == "company":
        if row_id != work.tenant_id:
            raise HTTPException(404, "Company not found")
        return work.session.get(Tenant, work.tenant_id)
    spec = resources.get(kind)
    if not spec:
        raise HTTPException(404, "Discovery area not found")
    return get_row(work, spec, row_id)


@router.get("/approvals")
def inbox(
    work: Annotated[Workspace, Depends(require("records:approve"))],
    kind: str | None = None,
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
):
    queries = []
    kinds = [("company", "Company profile", Tenant)] + [
        (s.path, s.label, s.model) for s in resources.values()
    ]
    for key, label, model in kinds:
        if kind and kind != key:
            continue
        fields = [
            literal(key).label("kind"),
            model.id.label("id"),
            (model.name if hasattr(model, "name") else literal(label)).label("name"),
            model.revision.label("revision"),
            model.fact_metadata.label("fact_metadata"),
        ]
        where = [model.approval_status == "pending"]
        if model is Tenant:
            where.append(model.id == work.tenant_id)
        else:
            where.extend([model.tenant_id == work.tenant_id, model.archived.is_(False)])
        queries.append(select(*fields).where(*where))
    if not queries:
        raise HTTPException(404, "Discovery area not found")
    combined = union_all(*queries).subquery()
    total = work.session.scalar(select(func.count()).select_from(combined))
    rows = work.session.execute(
        select(combined).order_by(combined.c.kind, combined.c.id).limit(limit).offset(offset)
    ).mappings()
    return {
        "items": [dict(row) for row in rows],
        "total": total,
        "kinds": [{"key": key, "label": label} for key, label, _ in kinds],
    }


class Decision(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    decision: Literal["approved", "rejected"]
    reason: str = Field(min_length=1, max_length=4000)
    revision: int = Field(ge=1)


@router.post("/approvals/{kind}/{row_id}")
def decide(
    kind: str,
    row_id: UUID,
    body: Decision,
    work: Annotated[Workspace, Depends(require("records:approve"))],
):
    lock_workspace(work)
    row = review_record(work, kind, row_id)
    if row.revision != body.revision:
        raise HTTPException(409, "The record changed. Reload before reviewing.")
    metadata = dict(row.fact_metadata)
    if kind == "company" and not metadata:
        metadata = facts({key: getattr(row, key) for key in CompanyInput.model_fields})
        for value in metadata.values():
            value["last_observed_at"] = row.updated_at.isoformat()
    row.fact_metadata = {
        key: dict(value, approval_status=body.decision) for key, value in metadata.items()
    }
    row.approval_status = body.decision
    row.revision += 1
    record(
        work.session,
        work.user.id,
        work.tenant_id,
        "record." + body.decision,
        kind,
        row.id,
        {"reason": body.reason},
    )
    work.session.flush()
    return serialize(row)
