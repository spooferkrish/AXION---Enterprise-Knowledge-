from typing import Annotated

from fastapi import APIRouter, Depends

from app.core.permissions import Workspace, lock_workspace, require
from app.modules.reporting import analyze_inventory, collect_inventory

router = APIRouter(prefix="/api/tenants/{tenant_id}", tags=["discovery reports"])


@router.get("/discovery-report")
def report(work: Annotated[Workspace, Depends(require("inventory:read"))]):
    lock_workspace(work, read=True)
    return analyze_inventory(*collect_inventory(work))
