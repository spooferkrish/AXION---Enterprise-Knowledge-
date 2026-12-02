from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy import select

from app.core.permissions import Workspace, require
from app.database.base import serialize
from app.modules.discovery import get_row, resources

from .models import WorkflowStep

router = APIRouter(prefix="/api/tenants/{tenant_id}", tags=["workflow maps"])


@router.get("/workflow-map/{row_id}")
def workflow_map(row_id: UUID, work: Annotated[Workspace, Depends(require("inventory:read"))]):
    workflow = get_row(work, resources["workflows"], row_id)
    steps = work.session.scalars(
        select(WorkflowStep)
        .where(
            WorkflowStep.tenant_id == work.tenant_id,
            WorkflowStep.workflow_id == row_id,
            WorkflowStep.archived.is_(False),
        )
        .order_by(WorkflowStep.step_order)
    )
    return {"workflow": serialize(workflow), "steps": [serialize(step) for step in steps]}
