from uuid import UUID

from pydantic import Field

from app.modules.discovery import DiscoveryInput


class OrganizationInput(DiscoveryInput):
    name: str = Field(min_length=1, max_length=200)
    identifier: str = Field(default="", max_length=200)
    parent_id: UUID | None = Field(default=None, json_schema_extra={"resource": "organizations"})


class BranchInput(DiscoveryInput):
    name: str = Field(min_length=1, max_length=200)
    organization_id: UUID = Field(json_schema_extra={"resource": "organizations"})
    location: str = Field(min_length=1, max_length=500)
