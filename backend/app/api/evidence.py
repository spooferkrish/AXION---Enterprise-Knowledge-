from datetime import datetime, timezone
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field

from app.api.approvals import review_record
from app.audit import record
from app.core.permissions import Workspace, authorize, lock_workspace, require
from app.modules.discovery import facts, get_row, resources
from app.modules.tenants.schemas import CompanyInput

router = APIRouter(prefix="/api/tenants/{tenant_id}", tags=["evidence"])


def schema_for(kind):
    return CompanyInput if kind == "company" else resources[kind].schema


@router.get("/evidence/{kind}/{row_id}")
def evidence(
    kind: str, row_id: UUID, work: Annotated[Workspace, Depends(require("inventory:read"))]
):
    row = review_record(work, kind, row_id)
    fields = []
    for key, field in schema_for(kind).model_fields.items():
        value = getattr(row, key)
        reference = (field.json_schema_extra or {}).get("resource")
        linked = (
            work.session.get(resources[reference].model, value) if reference and value else None
        )
        meta = row.fact_metadata.get(key, facts({key: value}, source="unknown")[key])
        owner = (
            work.session.get(resources["employees"].model, UUID(meta["owner_id"]))
            if meta.get("owner_id")
            else None
        )
        fields.append(
            {
                "key": key,
                "label": field.title or key.replace("_", " ").capitalize(),
                "value": value,
                "linked_name": getattr(linked, "name", None),
                "metadata": meta,
                "owner_name": getattr(owner, "name", None),
            }
        )
    return {
        "id": row.id,
        "kind": kind,
        "name": getattr(row, "name", kind),
        "revision": row.revision,
        "approval_status": row.approval_status,
        "fields": fields,
    }


class EvidenceInput(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    revision: int = Field(ge=1)
    fields: list[str] | None = Field(default=None, max_length=100)
    verification_state: Literal["confirmed", "inferred", "unknown", "stale"]
    reason: str = Field(min_length=1, max_length=4000)
    source_provenance: Literal["admin_entry", "interview", "infrastructure_export"] | None = None
    owner_id: UUID | None = None
    confidence: float | None = Field(default=None, ge=0, le=1)
    last_observed_at: AwareDatetime | None = None


@router.post("/evidence/{kind}/{row_id}")
def verify(
    kind: str,
    row_id: UUID,
    body: EvidenceInput,
    work: Annotated[Workspace, Depends(require("inventory:write"))],
):
    if body.verification_state == "confirmed":
        authorize(work, "verification:confirm")
    lock_workspace(work)
    row = review_record(work, kind, row_id)
    if row.revision != body.revision:
        raise HTTPException(409, "This record changed. Reload before verifying.")
    keys = body.fields if body.fields is not None else list(schema_for(kind).model_fields)
    if not keys or not set(keys) <= set(schema_for(kind).model_fields):
        raise HTTPException(422, "Select known discovery fields")
    if body.owner_id:
        get_row(work, resources["employees"], body.owner_id)
    now = datetime.now(timezone.utc)
    if body.last_observed_at and body.last_observed_at > now:
        raise HTTPException(422, "Observation time cannot be in the future")
    metadata = dict(row.fact_metadata)
    for key in keys:
        value = getattr(row, key)
        if body.verification_state == "confirmed" and value == "unknown":
            raise HTTPException(422, "Unknown values must remain unverified")
        meta = dict(metadata.get(key, facts({key: value}, source="unknown")[key]))
        meta.update(
            verification_state=body.verification_state,
            approval_status="pending",
            evidence_note=body.reason,
        )
        if body.source_provenance:
            meta["source_provenance"] = body.source_provenance
        if "owner_id" in body.model_fields_set:
            meta["owner_id"] = str(body.owner_id) if body.owner_id else None
        if "confidence" in body.model_fields_set:
            meta["confidence"] = body.confidence
        if body.last_observed_at:
            meta["last_observed_at"] = body.last_observed_at.astimezone(timezone.utc).isoformat()
        elif body.verification_state == "confirmed":
            meta["last_observed_at"] = now.isoformat()
        metadata[key] = meta
    row.fact_metadata = metadata
    row.approval_status = "pending"
    row.revision += 1
    record(
        work.session,
        work.user.id,
        work.tenant_id,
        "facts.verified",
        kind,
        row.id,
        {"fields": keys, "state": body.verification_state, "reason": body.reason},
    )
    work.session.flush()
    return {"id": row.id, "revision": row.revision, "fact_metadata": row.fact_metadata}
