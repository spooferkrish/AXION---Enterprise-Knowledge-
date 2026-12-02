from typing import Literal

from pydantic import BaseModel, ConfigDict


class DigitalEnvironmentProfile(BaseModel):
    model_config = ConfigDict(extra="forbid")
    schema_version: Literal[1] = 1
    tenant: dict
    organization: dict
    employees: dict
    applications: list[dict]
    permissions: list[dict]
    data_sources: list[dict]
    workflows: list[dict]
    governance: dict
    discovery: dict
