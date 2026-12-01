from uuid import UUID
from sqlalchemy import String,ForeignKeyConstraint,UniqueConstraint,CheckConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped,mapped_column
from app.database.base import Base,TenantRecord,tenant_args

class DataSource(TenantRecord,Base):
    __tablename__="data_sources"
    name:Mapped[str]=mapped_column(String(200))
    source_type:Mapped[str]=mapped_column(String(200))
    application_id:Mapped[UUID|None]=mapped_column(default=None)
    owner_employee_id:Mapped[UUID|None]=mapped_column(default=None)
    location_description:Mapped[str]=mapped_column(String(2000),default="")
    __table_args__=tenant_args(CheckConstraint("source_type IN ('database','document','email','messaging','repository','other')"),ForeignKeyConstraint(["tenant_id","application_id"],["applications"+".tenant_id","applications"+".id"]),ForeignKeyConstraint(["tenant_id","owner_employee_id"],["employees"+".tenant_id","employees"+".id"]))

