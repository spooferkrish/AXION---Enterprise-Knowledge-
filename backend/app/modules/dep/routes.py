from typing import Annotated
from uuid import UUID
from fastapi import APIRouter,Depends,HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy import select
from app.core.permissions import Workspace,require
from app.database.base import serialize
from .models import DepVersion
from .service import generate_profile

router=APIRouter(prefix="/api/tenants/{tenant_id}/dep-versions",tags=["environment profiles"])

def get_version(work,row_id):
    row=work.session.scalar(select(DepVersion).where(DepVersion.tenant_id==work.tenant_id,DepVersion.id==row_id))
    if row is None or (work.role=="viewer" and row.approval_status!="approved"):
        raise HTTPException(404,"Environment profile not found")
    return row

@router.post("",status_code=201)
def generate(work:Annotated[Workspace,Depends(require("dep:draft"))]):
    version,run=generate_profile(work)
    if version is None:
        return JSONResponse({"detail":"Profile generation failed. The failed validation run is recorded.","run_id":str(run.id)},status_code=500)
    return serialize(version)

@router.get("/{row_id}")
def detail(row_id:UUID,work:Annotated[Workspace,Depends(require("dep:read"))]):
    return serialize(get_version(work,row_id))
