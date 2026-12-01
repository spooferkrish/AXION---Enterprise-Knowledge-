from uuid import UUID
from sqlalchemy import String,ForeignKeyConstraint,UniqueConstraint,CheckConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped,mapped_column,validates
from app.database.base import Base,TenantRecord,tenant_args

class Integration(TenantRecord,Base):
    __tablename__="integrations"
    name:Mapped[str]=mapped_column(String(200))
    application_id:Mapped[UUID]
    connector_type:Mapped[str]=mapped_column(String(200))
    consent_status:Mapped[str]=mapped_column(String(30),default="pending")
    health_status:Mapped[str]=mapped_column(String(30),default="not_connected")
    @validates("application_id","connector_type")
    def invalidate_consent(self,key,value):
        if getattr(self,key,None)!=value:
            self.consent_status="pending"
        return value
    __table_args__=tenant_args(ForeignKeyConstraint(["tenant_id","application_id"],["applications"+".tenant_id","applications"+".id"]))

