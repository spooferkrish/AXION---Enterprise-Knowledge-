from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from app.audit import record
from app.core.permissions import Workspace, lock_workspace, require
from app.database.base import serialize
from app.modules.discovery import get_row, resources

router = APIRouter(prefix="/api/tenants/{tenant_id}", tags=["consent"])


class ConsentInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    decision: Literal["approved", "rejected", "revoked"]
    reason: str = Field(min_length=1, max_length=4000)
    revision: int = Field(ge=1)


@router.post("/integrations/{row_id}/consent")
def consent(
    row_id: UUID,
    body: ConsentInput,
    work: Annotated[Workspace, Depends(require("integrations:approve"))],
):
    lock_workspace(work)
    row = get_row(work, resources["integrations"], row_id)
    if row.revision != body.revision:
        raise HTTPException(409, "Integration request changed. Reload before deciding.")
    row.consent_status = body.decision
    row.health_status = "not_connected"
    row.revision += 1
    record(
        work.session,
        work.user.id,
        work.tenant_id,
        "integration." + body.decision,
        "integrations",
        row.id,
        {"reason": body.reason},
    )
    work.session.flush()
    return serialize(row)
