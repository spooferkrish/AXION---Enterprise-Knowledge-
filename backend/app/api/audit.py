from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select

from app.audit import AuditEvent
from app.core.permissions import Workspace, require
from app.database.base import serialize

router = APIRouter(prefix="/api/tenants/{tenant_id}", tags=["audit"])


@router.get("/audit-events")
def history(
    work: Annotated[Workspace, Depends(require("audit:read"))],
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
):
    where = AuditEvent.tenant_id == work.tenant_id
    total = work.session.scalar(select(func.count()).select_from(AuditEvent).where(where))
    rows = work.session.scalars(
        select(AuditEvent)
        .where(where)
        .order_by(AuditEvent.created_at.desc(), AuditEvent.id)
        .limit(limit)
        .offset(offset)
    )
    return {"items": [serialize(row) for row in rows], "total": total}
