from typing import Literal
from uuid import UUID

from pydantic import Field, model_validator

from app.modules.discovery import DiscoveryInput


class EmployeeInput(DiscoveryInput):
    name: str = Field(max_length=200, min_length=1)
    employee_code: str = Field(max_length=100, min_length=1)
    work_email: str = Field(max_length=320, min_length=1, pattern="^[^\\s@]+@[^\\s@]+\\.[^\\s@]+$")
    job_title: str = Field(default="", max_length=200)
    employment_status: Literal["active", "inactive", "leave"] = Field(
        default="active", max_length=200
    )
    manager_id: UUID | None = Field(default=None, json_schema_extra={"resource": "employees"})
    branch_id: UUID | None = Field(default=None, json_schema_extra={"resource": "branches"})

    @model_validator(mode="after")
    def normalize_email(self):
        self.work_email = self.work_email.lower()
        return self


class DepartmentMemberInput(DiscoveryInput):
    department_id: UUID = Field(json_schema_extra={"resource": "departments"})
    employee_id: UUID = Field(json_schema_extra={"resource": "employees"})
