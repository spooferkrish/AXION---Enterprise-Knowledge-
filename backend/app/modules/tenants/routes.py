from typing import Annotated, Literal
from uuid import UUID, uuid4
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.audit import record
from app.modules.discovery import facts
from app.core.permissions import Workspace, lock_workspace, require
from app.core.security import current_user
from app.database.base import serialize
from app.database.context import set_context
from app.database.session import get_session
from app.modules.tenants.models import Tenant, TenantMembership, User

router = APIRouter(prefix="/api", tags=["workspaces"])


class CompanyInput(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    name: str = Field(min_length=1, max_length=200)
    industry: str = Field(default="", max_length=200)
    company_size: str = Field(default="", max_length=100)
    business_model: str = Field(default="", max_length=500)
    business_needs: str = Field(default="", max_length=4000)
    headquarters: str = Field(default="", max_length=500)
    identifier: str = Field(default="", max_length=200)


class CompanyUpdate(CompanyInput):
    revision: int = Field(ge=1)


@router.get("/me")
def me(user: Annotated[User, Depends(current_user)]):
    return {"id":user.id, "email":user.email}


@router.get("/tenants")
def list_workspaces(user: Annotated[User, Depends(current_user)], session: Annotated[Session, Depends(get_session)]):
    memberships = session.scalars(select(TenantMembership).where(TenantMembership.user_id == user.id, TenantMembership.active.is_(True))).all()
    result = []
    for member in memberships:
        set_context(session, tenant_id=member.tenant_id)
        tenant = session.get(Tenant, member.tenant_id)
        result.append({"id":tenant.id, "name":tenant.name, "role":member.role})
    return result


@router.post("/tenants", status_code=201)
def create_workspace(body: CompanyInput, user: Annotated[User, Depends(current_user)], session: Annotated[Session, Depends(get_session)]):
    tenant_id = uuid4()
    set_context(session, tenant_id=tenant_id)
    tenant = Tenant(id=tenant_id, **body.model_dump(),fact_metadata=facts(body.model_dump()))
    session.add(tenant)
    session.flush()
    session.add(TenantMembership(tenant_id=tenant.id, user_id=user.id, role="admin"))
    record(session,user.id,tenant.id,"workspace.created","tenants",tenant.id)
    session.flush()
    return serialize(tenant)


@router.get("/tenants/{tenant_id}/profile")
def profile(work: Annotated[Workspace, Depends(require("inventory:read"))]):
    return serialize(work.session.get(Tenant,work.tenant_id))


@router.put("/tenants/{tenant_id}/profile")
def update_profile(body:CompanyUpdate,work:Annotated[Workspace,Depends(require("inventory:write"))]):
    tenant=lock_workspace(work)
    if tenant.revision!=body.revision:
        raise HTTPException(409,"Company profile changed. Reload before saving.")
    metadata=dict(tenant.fact_metadata)
    for key,value in body.model_dump(exclude={"revision"}).items():
        if getattr(tenant,key)!=value:
            setattr(tenant,key,value)
            metadata[key]=facts({key:value})[key]
            tenant.approval_status="pending"
    tenant.fact_metadata=metadata
    tenant.revision+=1
    record(work.session,work.user.id,work.tenant_id,"profile.updated","tenants",tenant.id)
    work.session.flush()
    return serialize(tenant)

