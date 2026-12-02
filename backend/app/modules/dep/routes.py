from datetime import datetime, timezone
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse
from sqlalchemy import func, select

from app.api.approvals import Decision
from app.audit import record
from app.core.permissions import Workspace, lock_workspace, require
from app.database.base import serialize

from .export import render_pdf
from .models import DepVersion
from .service import generate_profile

router = APIRouter(prefix="/api/tenants/{tenant_id}/dep-versions", tags=["environment profiles"])


def get_version(work, row_id):
    row = work.session.scalar(
        select(DepVersion).where(DepVersion.tenant_id == work.tenant_id, DepVersion.id == row_id)
    )
    if row is None or (work.role == "viewer" and row.approval_status != "approved"):
        raise HTTPException(404, "Environment profile not found")
    return row


@router.post("", status_code=201)
def generate(work: Annotated[Workspace, Depends(require("dep:draft"))]):
    version, run = generate_profile(work)
    if version is None:
        return JSONResponse(
            {
                "detail": "Profile generation failed. The failed validation run is recorded.",
                "run_id": str(run.id),
            },
            status_code=500,
        )
    return serialize(version)


@router.get("")
def history(
    work: Annotated[Workspace, Depends(require("dep:read"))],
    limit: int = Query(default=20, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
):
    filters = [DepVersion.tenant_id == work.tenant_id]
    if work.role == "viewer":
        filters.append(DepVersion.approval_status == "approved")
    fields = (
        DepVersion.id,
        DepVersion.version_number,
        DepVersion.approval_status,
        DepVersion.created_at,
        DepVersion.revision,
    )
    rows = work.session.execute(
        select(*fields)
        .where(*filters)
        .order_by(DepVersion.version_number.desc())
        .limit(limit)
        .offset(offset)
    ).mappings()
    total = work.session.scalar(select(func.count()).select_from(DepVersion).where(*filters))
    return {"items": [dict(row) for row in rows], "total": total}


@router.post("/{row_id}/approval")
def approve(
    row_id: UUID, body: Decision, work: Annotated[Workspace, Depends(require("dep:approve"))]
):
    lock_workspace(work)
    version = get_version(work, row_id)
    if version.revision != body.revision:
        raise HTTPException(409, "Profile review changed. Reload before deciding.")
    version.approval_status = body.decision
    version.approved_by_id = work.user.id if body.decision == "approved" else None
    version.approved_at = datetime.now(timezone.utc) if body.decision == "approved" else None
    version.approval_reason = body.reason
    version.revision += 1
    record(
        work.session,
        work.user.id,
        work.tenant_id,
        "dep." + body.decision,
        "dep-versions",
        version.id,
        {"reason": body.reason},
    )
    work.session.flush()
    return serialize(version)


@router.get("/{row_id}")
def detail(row_id: UUID, work: Annotated[Workspace, Depends(require("dep:read"))]):
    return serialize(get_version(work, row_id))


@router.get("/{row_id}/export")
def export(
    row_id: UUID,
    work: Annotated[Workspace, Depends(require("dep:read"))],
    format: Literal["json", "pdf"] = "json",
):
    version = get_version(work, row_id)
    headers = {
        "Content-Disposition": f'attachment; filename="axion-dep-v{version.version_number}.{format}"',
        "Cache-Control": "no-store",
    }
    if format == "json":
        response = JSONResponse(jsonable_encoder(serialize(version)), headers=headers)
    else:
        try:
            content = render_pdf(version)
        except (ImportError, OSError) as error:
            raise HTTPException(
                503, "PDF rendering is unavailable. JSON export is available."
            ) from error
        response = Response(content, media_type="application/pdf", headers=headers)
    record(
        work.session,
        work.user.id,
        work.tenant_id,
        "dep.exported",
        "dep-versions",
        version.id,
        {"format": format, "version": version.version_number},
    )
    work.session.flush()
    return response
