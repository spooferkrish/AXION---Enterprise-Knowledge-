import csv
import io
from typing import Annotated

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from pydantic import ValidationError
from sqlalchemy import select

from app.audit import record
from app.core.permissions import Workspace, lock_workspace, require
from app.modules.discovery import create_record, resources, validate_links

from .models import Employee
from .schemas import EmployeeInput

router = APIRouter(prefix="/api/tenants/{tenant_id}/imports/employees", tags=["imports"])
MAX_BYTES = 5 * 1024 * 1024
MAX_ROWS = 10000


def review(file, work):
    raw = file.file.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise HTTPException(413, "CSV files must be no larger than 5 MB")
    try:
        reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig")), strict=True)
        headers = reader.fieldnames or []
        if (
            not headers
            or len(set(headers)) != len(headers)
            or not set(headers) <= set(EmployeeInput.model_fields)
        ):
            raise HTTPException(
                422, "Use the employee CSV template with unique, supported column names"
            )
        required = {"name", "employee_code", "work_email"}
        if not required <= set(headers):
            raise HTTPException(422, "CSV requires name, employee_code, and work_email columns")
        existing = work.session.execute(
            select(Employee.employee_code, Employee.work_email).where(
                Employee.tenant_id == work.tenant_id
            )
        ).all()
        codes = {r.employee_code for r in existing}
        emails = {r.work_email for r in existing}
        valid = []
        errors = []
        total = 0
        for line, row in enumerate(reader, start=2):
            total += 1
            if total > MAX_ROWS:
                raise HTTPException(413, "CSV files must contain at most 10,000 employees")
            try:
                values = {k: v for k, v in row.items() if v not in (None, "")}
                body = EmployeeInput.model_validate(values)
                if body.employee_code in codes or body.work_email in emails:
                    raise ValueError(
                        "Employee code or work email already exists in this file or workspace"
                    )
                validate_links(work, resources["employees"], body.model_dump())
                codes.add(body.employee_code)
                emails.add(body.work_email)
                valid.append(body)
            except (ValidationError, ValueError, HTTPException) as exc:
                errors.append(
                    {
                        "line": line,
                        "message": str(exc)
                        if not isinstance(exc, HTTPException)
                        else str(exc.detail),
                    }
                )
        if not total:
            raise HTTPException(422, "CSV contains no employee rows")
        return total, valid, errors
    except (UnicodeError, csv.Error) as exc:
        raise HTTPException(422, "CSV must be valid UTF-8, comma-separated text") from exc


@router.post("/preview")
def preview(
    work: Annotated[Workspace, Depends(require("inventory:write"))],
    file: Annotated[UploadFile, File()],
):
    total, valid, errors = review(file, work)
    return {
        "total": total,
        "valid": len(valid),
        "errors": errors[:100],
        "error_count": len(errors),
        "preview": [row.model_dump(mode="json") for row in valid[:20]],
    }


@router.post("", status_code=201)
def importing(
    work: Annotated[Workspace, Depends(require("inventory:write"))],
    file: Annotated[UploadFile, File()],
):
    lock_workspace(work)
    total, valid, errors = review(file, work)
    if errors:
        raise HTTPException(
            422, {"message": "No employees imported. Fix all invalid rows.", "errors": errors[:100]}
        )
    for body in valid:
        create_record(work, resources["employees"], body, source="csv_import")
    record(
        work.session,
        work.user.id,
        work.tenant_id,
        "employees.imported",
        "tenants",
        work.tenant_id,
        {"count": total},
    )
    work.session.flush()
    return {"imported": total}
