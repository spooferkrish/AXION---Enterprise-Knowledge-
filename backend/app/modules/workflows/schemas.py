from typing import Literal
from uuid import UUID

from pydantic import Field

from app.modules.discovery import DiscoveryInput


class WorkflowInput(DiscoveryInput):
    name: str = Field(max_length=200, min_length=1)
    department_id: UUID = Field(json_schema_extra={"resource": "departments"})
    owner_employee_id: UUID | None = Field(
        default=None, json_schema_extra={"resource": "employees"}
    )
    description: str = Field(default="", max_length=4000)
    dependency_notes: str = Field(default="", max_length=4000)


class WorkflowStepInput(DiscoveryInput):
    name: str = Field(max_length=200, min_length=1)
    workflow_id: UUID = Field(json_schema_extra={"resource": "workflows"})
    step_order: int = Field(ge=1)
    responsible_employee_id: UUID | None = Field(
        default=None, json_schema_extra={"resource": "employees"}
    )
    approval_type: Literal["none", "manager", "owner"] = Field(default="none", max_length=200)
    approver_employee_id: UUID | None = Field(
        default=None, json_schema_extra={"resource": "employees"}
    )
    application_id: UUID | None = Field(
        default=None, json_schema_extra={"resource": "applications"}
    )
    handoff_notes: str = Field(default="", max_length=4000)
