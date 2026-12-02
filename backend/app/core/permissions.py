from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Annotated
from uuid import UUID

import casbin
from fastapi import Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import current_user
from app.database.context import set_context
from app.database.session import get_session
from app.modules.tenants.models import Tenant, TenantMembership, User


@lru_cache
def enforcer():
    folder = Path(__file__).parent
    return casbin.Enforcer(str(folder / "rbac.conf"), str(folder / "policy.csv"))


@dataclass
class Workspace:
    session: Session
    user: User
    tenant_id: UUID
    role: str


def workspace(
    tenant_id: UUID,
    user: Annotated[User, Depends(current_user)],
    session: Annotated[Session, Depends(get_session)],
):
    membership = session.scalar(
        select(TenantMembership).where(
            TenantMembership.tenant_id == tenant_id,
            TenantMembership.user_id == user.id,
            TenantMembership.active.is_(True),
        )
    )
    if membership is None:
        raise HTTPException(404, "Workspace not found")
    set_context(session, tenant_id=tenant_id)
    return Workspace(session, user, tenant_id, membership.role)


def authorize(work: Workspace, action: str):
    if not enforcer().enforce(work.role, action):
        raise HTTPException(403, "Your workspace role does not allow this action")


def require(action: str):
    def dependency(work: Annotated[Workspace, Depends(workspace)]):
        authorize(work, action)
        return work

    return dependency


def lock_workspace(work: Workspace, *, read: bool = False):
    # shortcut: serialize tenant writes for consistent trees and snapshots; revisit for high write volume.
    return work.session.scalar(
        select(Tenant).where(Tenant.id == work.tenant_id).with_for_update(read=read)
    )
