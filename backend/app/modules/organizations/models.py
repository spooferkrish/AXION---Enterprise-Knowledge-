from uuid import UUID

from sqlalchemy import ForeignKeyConstraint, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base, TenantRecord, tenant_args


class Organization(TenantRecord, Base):
    __tablename__ = "organizations"
    name: Mapped[str] = mapped_column(String(200))
    identifier: Mapped[str] = mapped_column(String(200), default="")
    parent_id: Mapped[UUID | None]
    __table_args__ = tenant_args(
        ForeignKeyConstraint(
            ["tenant_id", "parent_id"], ["organizations.tenant_id", "organizations.id"]
        )
    )


class Branch(TenantRecord, Base):
    __tablename__ = "branches"
    name: Mapped[str] = mapped_column(String(200))
    organization_id: Mapped[UUID]
    location: Mapped[str] = mapped_column(String(500))
    __table_args__ = tenant_args(
        ForeignKeyConstraint(
            ["tenant_id", "organization_id"], ["organizations.tenant_id", "organizations.id"]
        )
    )
