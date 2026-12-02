from uuid import UUID

from sqlalchemy import ForeignKeyConstraint, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base, TenantRecord, tenant_args


class Department(TenantRecord, Base):
    __tablename__ = "departments"
    name: Mapped[str] = mapped_column(String(200))
    organization_id: Mapped[UUID]
    parent_id: Mapped[UUID | None] = mapped_column(default=None)
    description: Mapped[str] = mapped_column(String(4000), default="")
    owner_employee_id: Mapped[UUID | None] = mapped_column(default=None)
    __table_args__ = tenant_args(
        ForeignKeyConstraint(
            ["tenant_id", "organization_id"],
            ["organizations" + ".tenant_id", "organizations" + ".id"],
        ),
        ForeignKeyConstraint(
            ["tenant_id", "parent_id"], ["departments" + ".tenant_id", "departments" + ".id"]
        ),
        ForeignKeyConstraint(
            ["tenant_id", "owner_employee_id"], ["employees" + ".tenant_id", "employees" + ".id"]
        ),
    )
