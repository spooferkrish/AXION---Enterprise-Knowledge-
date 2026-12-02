from pydantic import BaseModel, ConfigDict, Field


class CompanyInput(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    name: str = Field(min_length=1, max_length=200)
    industry: str = Field(default="", max_length=200)
    company_size: str = Field(default="", max_length=100)
    business_model: str = Field(default="", max_length=500)
    business_needs: str = Field(default="", max_length=4000)
    headquarters: str = Field(default="", max_length=500)
    identifier: str = Field(default="", max_length=200)


class CompanyUpdate(CompanyInput):
    revision: int = Field(ge=1)
