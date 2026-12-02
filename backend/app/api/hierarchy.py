from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select

from app.core.permissions import Workspace, require
from app.database.base import serialize
from app.modules.discovery import resources

router = APIRouter(prefix="/api/tenants/{tenant_id}", tags=["hierarchies"])


@router.get("/hierarchy/{kind}")
def hierarchy(kind: str, work: Annotated[Workspace, Depends(require("inventory:read"))]):
    spec = resources.get(kind)
    if not spec or not spec.hierarchy_field:
        raise HTTPException(404, "Hierarchy not found")
    return [
        serialize(row)
        for row in work.session.scalars(
            select(spec.model)
            .where(spec.model.tenant_id == work.tenant_id, spec.model.archived.is_(False))
            .order_by(spec.model.created_at)
        )
    ]
