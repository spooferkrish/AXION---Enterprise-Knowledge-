from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select

from app.core.permissions import Workspace, require
from app.modules.discovery import resources
from app.modules.verification import verification_state

router = APIRouter(prefix="/api/tenants/{tenant_id}", tags=["access matrix"])


@router.get("/access-matrix")
def matrix(
    work: Annotated[Workspace, Depends(require("inventory:read"))],
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    search: str = Query(default="", max_length=200),
):
    model = resources["resource-permissions"].model
    filters = [model.tenant_id == work.tenant_id, model.archived.is_(False), model.active.is_(True)]
    if search:
        filters.append(model.name.ilike("%" + search + "%"))
    total = work.session.scalar(select(func.count()).select_from(model).where(*filters))
    result = []
    for row in work.session.scalars(
        select(model).where(*filters).order_by(model.name, model.id).limit(limit).offset(offset)
    ):
        subject_kind, subject_id = next(
            (kind, getattr(row, key))
            for kind, key in (
                ("employees", "employee_id"),
                ("groups", "group_id"),
                ("enterprise-roles", "role_id"),
            )
            if getattr(row, key) is not None
        )
        subject = work.session.get(resources[subject_kind].model, subject_id)
        source_id = getattr(row, "data_source_id", None)
        target = work.session.get(
            resources["data-sources" if source_id else "applications"].model,
            source_id or row.application_id,
        )
        result.append(
            {
                "id": row.id,
                "name": row.name,
                "subject_type": subject_kind,
                "subject": subject.name,
                "resource": target.name,
                "access_model": row.access_model,
                "access_level": row.access_level,
                "verification_state": verification_state(row),
            }
        )
    return {"items": result, "total": total}
