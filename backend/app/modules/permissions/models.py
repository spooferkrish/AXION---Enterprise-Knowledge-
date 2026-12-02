from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKeyConstraint, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base, TenantRecord, tenant_args


class ResourcePermission(TenantRecord, Base):
    __tablename__ = "resource_permissions"
    name: Mapped[str] = mapped_column(String(200))
    employee_id: Mapped[UUID | None] = mapped_column(default=None)
    group_id: Mapped[UUID | None] = mapped_column(default=None)
    role_id: Mapped[UUID | None] = mapped_column(default=None)
    application_id: Mapped[UUID | None] = mapped_column(default=None)
    access_model: Mapped[str] = mapped_column(String(200), default="rbac")
    access_level: Mapped[str] = mapped_column(String(500))
    conditions: Mapped[dict] = mapped_column(JSONB, default=dict)
    active: Mapped[bool] = mapped_column(default=True)
    data_source_id: Mapped[UUID | None] = mapped_column(default=None)
    __table_args__ = tenant_args(
        ForeignKeyConstraint(
            ["tenant_id", "employee_id"], ["employees" + ".tenant_id", "employees" + ".id"]
        ),
        ForeignKeyConstraint(
            ["tenant_id", "group_id"], ["groups" + ".tenant_id", "groups" + ".id"]
        ),
        ForeignKeyConstraint(
            ["tenant_id", "role_id"],
            ["enterprise_roles" + ".tenant_id", "enterprise_roles" + ".id"],
        ),
        ForeignKeyConstraint(
            ["tenant_id", "application_id"], ["applications" + ".tenant_id", "applications" + ".id"]
        ),
        CheckConstraint("access_model IN ('rbac','group_based','abac')"),
        ForeignKeyConstraint(
            ["tenant_id", "data_source_id"], ["data_sources" + ".tenant_id", "data_sources" + ".id"]
        ),
        CheckConstraint("num_nonnulls(employee_id,group_id,role_id)=1"),
        CheckConstraint("num_nonnulls(application_id,data_source_id)=1"),
    )
