from typing import Annotated, Literal
from uuid import UUID, uuid4
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.audit import record
from app.core.permissions import Workspace, lock_workspace, require
from app.core.security import current_user
from app.database.base import serialize
from app.database.context import set_context
from app.database.session import get_session
from app.modules.tenants.models import Tenant, TenantMembership, User

from app.modules.tenants.routes import router

class MemberInput(BaseModel):
    model_config=ConfigDict(extra="forbid")
    user_id:UUID
    role:Literal["admin","editor","viewer"]
    active:bool=True


@router.get("/tenants/{tenant_id}/memberships")
def memberships(work:Annotated[Workspace,Depends(require("tenant:manage"))]):
    return [serialize(row) for row in work.session.scalars(select(TenantMembership).where(TenantMembership.tenant_id==work.tenant_id))]


@router.put("/tenants/{tenant_id}/memberships")
def save_membership(body:MemberInput,work:Annotated[Workspace,Depends(require("tenant:manage"))]):
    lock_workspace(work)
    members=work.session.scalars(select(TenantMembership).where(TenantMembership.tenant_id==work.tenant_id)).all()
    member=next((m for m in members if m.user_id==body.user_id),None)
    if member and member.active and member.role=="admin" and (not body.active or body.role!="admin"):
        if sum(m.active and m.role=="admin" for m in members)<=1:
            raise HTTPException(409,"The workspace must retain an active administrator")
    if member:
        member.role,member.active=body.role,body.active
    else:
        member=TenantMembership(tenant_id=work.tenant_id,**body.model_dump())
        work.session.add(member)
    work.session.flush()
    record(work.session,work.user.id,work.tenant_id,"membership.updated","tenant_memberships",member.id,{"role":body.role,"active":body.active})
    return serialize(member)
