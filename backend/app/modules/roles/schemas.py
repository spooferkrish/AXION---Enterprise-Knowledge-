from uuid import UUID

from pydantic import Field, model_validator

from app.modules.discovery import DiscoveryInput


class EnterpriseRoleInput(DiscoveryInput):
    name: str = Field(max_length=200, min_length=1)
    description: str = Field(default="", max_length=4000)
    provider_id: UUID | None = Field(
        default=None, json_schema_extra={"resource": "identity-providers"}
    )


class EnterpriseRoleAssignmentInput(DiscoveryInput):
    role_id: UUID = Field(json_schema_extra={"resource": "enterprise-roles"})
    employee_id: UUID | None = Field(default=None, json_schema_extra={"resource": "employees"})
    group_id: UUID | None = Field(default=None, json_schema_extra={"resource": "groups"})

    @model_validator(mode="after")
    def exclusive_subject(self):
        if sum(value is not None for value in (self.employee_id, self.group_id)) != 1:
            raise ValueError("Choose exactly one employee or group")
        return self
