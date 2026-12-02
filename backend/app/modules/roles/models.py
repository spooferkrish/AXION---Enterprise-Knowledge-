from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKeyConstraint, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base, TenantRecord, tenant_args


class EnterpriseRole(TenantRecord, Base):
    __tablename__ = "enterprise_roles"
    name: Mapped[str] = mapped_column(String(200))
    description: Mapped[str] = mapped_column(String(4000), default="")
    provider_id: Mapped[UUID | None] = mapped_column(default=None)
    __table_args__ = tenant_args(
        ForeignKeyConstraint(
            ["tenant_id", "provider_id"],
            ["identity_providers" + ".tenant_id", "identity_providers" + ".id"],
        )
    )


class EnterpriseRoleAssignment(TenantRecord, Base):
    __tablename__ = "enterprise_role_assignments"
    role_id: Mapped[UUID]
    employee_id: Mapped[UUID | None] = mapped_column(default=None)
    group_id: Mapped[UUID | None] = mapped_column(default=None)
    __table_args__ = tenant_args(
        ForeignKeyConstraint(
            ["tenant_id", "role_id"],
            ["enterprise_roles" + ".tenant_id", "enterprise_roles" + ".id"],
        ),
        ForeignKeyConstraint(
            ["tenant_id", "employee_id"], ["employees" + ".tenant_id", "employees" + ".id"]
        ),
        ForeignKeyConstraint(
            ["tenant_id", "group_id"], ["groups" + ".tenant_id", "groups" + ".id"]
        ),
        CheckConstraint("num_nonnulls(employee_id,group_id)=1"),
    )
