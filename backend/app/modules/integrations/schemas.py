from uuid import UUID
from typing import Literal
from pydantic import Field,model_validator
from app.modules.discovery import DiscoveryInput

class IntegrationInput(DiscoveryInput):
    name:str=Field(max_length=200,min_length=1)
    application_id:UUID=Field(json_schema_extra={"resource":"applications"})
    connector_type:str=Field(max_length=200,min_length=1)

