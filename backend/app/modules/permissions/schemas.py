from typing import Literal
from uuid import UUID

from pydantic import Field, model_validator

from app.modules.discovery import DiscoveryInput


class ResourcePermissionInput(DiscoveryInput):
    name: str = Field(max_length=200, min_length=1)
    employee_id: UUID | None = Field(default=None, json_schema_extra={"resource": "employees"})
    group_id: UUID | None = Field(default=None, json_schema_extra={"resource": "groups"})
    role_id: UUID | None = Field(default=None, json_schema_extra={"resource": "enterprise-roles"})
    application_id: UUID | None = Field(
        default=None, json_schema_extra={"resource": "applications"}
    )
    access_model: Literal["rbac", "group_based", "abac"] = Field(default="rbac", max_length=200)
    access_level: str = Field(max_length=500, min_length=1)
    conditions: dict = Field(default={})
    active: bool = Field(default=True)
    data_source_id: UUID | None = Field(
        default=None, json_schema_extra={"resource": "data-sources"}
    )

    @model_validator(mode="after")
    def exclusive_subject(self):
        if sum(value is not None for value in (self.employee_id, self.group_id, self.role_id)) != 1:
            raise ValueError("Choose exactly one employee, group, or enterprise role")
        if self.access_model == "group_based" and self.group_id is None:
            raise ValueError("Group-based access requires a group")
        return self

    @model_validator(mode="after")
    def exclusive_resource(self):
        if sum(value is not None for value in (self.application_id, self.data_source_id)) != 1:
            raise ValueError("Choose exactly one application or data source")
        return self
