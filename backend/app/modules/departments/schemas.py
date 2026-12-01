from uuid import UUID
from typing import Literal
from pydantic import Field,model_validator
from app.modules.discovery import DiscoveryInput

class DepartmentInput(DiscoveryInput):
    name:str=Field(max_length=200,min_length=1)
    organization_id:UUID=Field(json_schema_extra={"resource":"organizations"})
    parent_id:UUID|None=Field(default=None,json_schema_extra={"resource":"departments"})
    description:str=Field(default="",max_length=4000)
    owner_employee_id:UUID|None=Field(default=None,json_schema_extra={"resource":"employees"})

