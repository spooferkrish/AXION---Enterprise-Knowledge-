from typing import Literal
from uuid import UUID

from pydantic import Field

from app.modules.discovery import DiscoveryInput


class DataSourceInput(DiscoveryInput):
    name: str = Field(max_length=200, min_length=1)
    source_type: Literal["database", "document", "email", "messaging", "repository", "other"] = (
        Field(max_length=200, min_length=1)
    )
    application_id: UUID | None = Field(
        default=None, json_schema_extra={"resource": "applications"}
    )
    owner_employee_id: UUID | None = Field(
        default=None, json_schema_extra={"resource": "employees"}
    )
    location_description: str = Field(default="", max_length=2000)
    classification: Literal["unknown", "public", "internal", "confidential", "restricted"] = Field(
        default="unknown", max_length=200
    )
    contains_personal_data: Literal["unknown", "yes", "no"] = Field(
        default="unknown", max_length=200
    )
    retention_days: int | None = Field(default=None, ge=0)
    data_residency: str = Field(default="", max_length=500)
    deletion_policy: str = Field(default="", max_length=2000)
