from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.permissions import Workspace, enforcer, lock_workspace, require
from app.core.security import current_user
from app.database.base import serialize
from app.database.context import set_context
from app.database.session import get_session
from app.modules.tenants.models import TenantMembership, User

from .models import DiscoveryRun
from .service import execute_run

router = APIRouter(prefix="/api", tags=["discovery runs"])


@router.post("/tenants/{tenant_id}/discovery-runs", status_code=201)
def run_discovery(work: Annotated[Workspace, Depends(require("inventory:write"))]):
    lock_workspace(work)
    return serialize(execute_run(work))


@router.get("/tenants/{tenant_id}/discovery-runs")
def history(
    work: Annotated[Workspace, Depends(require("inventory:read"))],
    limit: int = Query(default=20, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
):
    where = DiscoveryRun.tenant_id == work.tenant_id
    rows = work.session.execute(
        select(
            DiscoveryRun.id,
            DiscoveryRun.status,
            DiscoveryRun.created_at,
            DiscoveryRun.started_at,
            DiscoveryRun.completed_at,
            DiscoveryRun.error_message,
        )
        .where(where)
        .order_by(DiscoveryRun.created_at.desc(), DiscoveryRun.id)
        .limit(limit)
        .offset(offset)
    ).mappings()
    total = work.session.scalar(select(func.count()).select_from(DiscoveryRun).where(where))
    return {"items": [dict(row) for row in rows], "total": total}


@router.get("/discovery-runs/{row_id}")
def progress(
    row_id: UUID,
    user: Annotated[User, Depends(current_user)],
    session: Annotated[Session, Depends(get_session)],
):
    memberships = session.scalars(
        select(TenantMembership).where(
            TenantMembership.user_id == user.id, TenantMembership.active.is_(True)
        )
    ).all()
    for member in memberships:
        if not enforcer().enforce(member.role, "inventory:read"):
            continue
        set_context(session, tenant_id=member.tenant_id)
        row = session.scalar(
            select(DiscoveryRun).where(
                DiscoveryRun.id == row_id, DiscoveryRun.tenant_id == member.tenant_id
            )
        )
        if row:
            return serialize(row)
    raise HTTPException(404, "Discovery run not found")
