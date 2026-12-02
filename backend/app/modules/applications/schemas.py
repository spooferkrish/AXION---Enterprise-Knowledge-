from typing import Literal
from uuid import UUID

from pydantic import Field

from app.modules.discovery import DiscoveryInput


class ApplicationInput(DiscoveryInput):
    name: str = Field(max_length=200, min_length=1)
    vendor: str = Field(max_length=200, min_length=1)
    category: str = Field(max_length=200, min_length=1)
    department_id: UUID | None = Field(default=None, json_schema_extra={"resource": "departments"})
    deployment_type: Literal["saas", "on_premises", "hybrid"] = Field(
        default="saas", max_length=200
    )
    hosting_description: str = Field(default="", max_length=2000)
    api_available: bool = Field(default=False)
    lifecycle_status: Literal["active", "deprecated", "retired"] = Field(
        default="active", max_length=200
    )


class ApplicationOwnerInput(DiscoveryInput):
    application_id: UUID = Field(json_schema_extra={"resource": "applications"})
    employee_id: UUID = Field(json_schema_extra={"resource": "employees"})
    owner_type: Literal["business", "technical"] = Field(max_length=200, min_length=1)
