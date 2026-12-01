from uuid import UUID
from typing import Literal
from pydantic import Field,model_validator
from app.modules.discovery import DiscoveryInput

class GroupInput(DiscoveryInput):
    name:str=Field(max_length=200,min_length=1)
    provider_id:UUID|None=Field(default=None,json_schema_extra={"resource":"identity-providers"})
    description:str=Field(default="",max_length=4000)

class GroupMembershipInput(DiscoveryInput):
    group_id:UUID=Field(json_schema_extra={"resource":"groups"})
    employee_id:UUID=Field(json_schema_extra={"resource":"employees"})

