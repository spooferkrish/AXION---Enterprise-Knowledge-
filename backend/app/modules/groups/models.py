from uuid import UUID

from sqlalchemy import ForeignKeyConstraint, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base, TenantRecord, tenant_args


class Group(TenantRecord, Base):
    __tablename__ = "groups"
    name: Mapped[str] = mapped_column(String(200))
    provider_id: Mapped[UUID | None] = mapped_column(default=None)
    description: Mapped[str] = mapped_column(String(4000), default="")
    __table_args__ = tenant_args(
        ForeignKeyConstraint(
            ["tenant_id", "provider_id"],
            ["identity_providers" + ".tenant_id", "identity_providers" + ".id"],
        )
    )


class GroupMembership(TenantRecord, Base):
    __tablename__ = "group_memberships"
    group_id: Mapped[UUID]
    employee_id: Mapped[UUID]
    __table_args__ = tenant_args(
        ForeignKeyConstraint(
            ["tenant_id", "group_id"], ["groups" + ".tenant_id", "groups" + ".id"]
        ),
        ForeignKeyConstraint(
            ["tenant_id", "employee_id"], ["employees" + ".tenant_id", "employees" + ".id"]
        ),
        UniqueConstraint("tenant_id", "group_id", "employee_id"),
    )
