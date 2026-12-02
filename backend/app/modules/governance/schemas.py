from typing import Literal
from uuid import UUID

from pydantic import Field

from app.modules.discovery import DiscoveryInput


class GovernancePolicyInput(DiscoveryInput):
    name: str = Field(max_length=200, min_length=1)
    policy_type: Literal[
        "security",
        "classification",
        "privacy",
        "retention",
        "residency",
        "compliance",
        "infrastructure",
    ] = Field(max_length=200, min_length=1)
    policy_text: str = Field(
        max_length=8000,
        min_length=1,
        description="What rule applies, who is responsible, and what evidence supports it? Record the company policy in its own words.",
    )
    owner_employee_id: UUID | None = Field(
        default=None, json_schema_extra={"resource": "employees"}
    )
    applies_to_source_id: UUID | None = Field(
        default=None, json_schema_extra={"resource": "data-sources"}
    )
    classification: Literal["unknown", "public", "internal", "confidential", "restricted"] = Field(
        default="unknown",
        max_length=200,
        description="Which data classification does this policy describe?",
    )
    retention_days: int | None = Field(
        default=None,
        ge=0,
        description="How long must covered data be retained? Leave blank if unknown.",
    )
    data_residency: str = Field(
        default="", max_length=500, description="Where may the covered data be stored or processed?"
    )
    compliance_frameworks: str = Field(
        default="",
        max_length=2000,
        description="Which regulations, standards, or contractual requirements apply?",
    )
