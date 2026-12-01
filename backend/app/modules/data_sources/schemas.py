from uuid import UUID
from typing import Literal
from pydantic import Field,model_validator
from app.modules.discovery import DiscoveryInput

class DataSourceInput(DiscoveryInput):
    name:str=Field(max_length=200,min_length=1)
    source_type:Literal["database","document","email","messaging","repository","other"]=Field(max_length=200,min_length=1)
    application_id:UUID|None=Field(default=None,json_schema_extra={"resource":"applications"})
    owner_employee_id:UUID|None=Field(default=None,json_schema_extra={"resource":"employees"})
    location_description:str=Field(default="",max_length=2000)

