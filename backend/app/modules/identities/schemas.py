from typing import Literal
from uuid import UUID

from pydantic import Field

from app.modules.discovery import DiscoveryInput


class IdentityProviderInput(DiscoveryInput):
    name: str = Field(max_length=200, min_length=1)
    provider_type: Literal["entra", "google", "keycloak", "other"] = Field(
        default="other", max_length=200
    )
    description: str = Field(default="", max_length=4000)


class IdentityAccountInput(DiscoveryInput):
    name: str = Field(max_length=200, min_length=1)
    employee_id: UUID = Field(json_schema_extra={"resource": "employees"})
    provider_id: UUID = Field(json_schema_extra={"resource": "identity-providers"})
    external_subject: str = Field(max_length=500, min_length=1)
    account_status: Literal["active", "disabled"] = Field(default="active", max_length=200)
