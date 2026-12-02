from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKeyConstraint, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base, TenantRecord, tenant_args


class Application(TenantRecord, Base):
    __tablename__ = "applications"
    name: Mapped[str] = mapped_column(String(200))
    vendor: Mapped[str] = mapped_column(String(200))
    category: Mapped[str] = mapped_column(String(200))
    department_id: Mapped[UUID | None] = mapped_column(default=None)
    deployment_type: Mapped[str] = mapped_column(String(200), default="saas")
    hosting_description: Mapped[str] = mapped_column(String(2000), default="")
    api_available: Mapped[bool] = mapped_column(default=False)
    lifecycle_status: Mapped[str] = mapped_column(String(200), default="active")
    __table_args__ = tenant_args(
        ForeignKeyConstraint(
            ["tenant_id", "department_id"], ["departments" + ".tenant_id", "departments" + ".id"]
        ),
        CheckConstraint("deployment_type IN ('saas','on_premises','hybrid')"),
        CheckConstraint("lifecycle_status IN ('active','deprecated','retired')"),
    )


class ApplicationOwner(TenantRecord, Base):
    __tablename__ = "application_owners"
    application_id: Mapped[UUID]
    employee_id: Mapped[UUID]
    owner_type: Mapped[str] = mapped_column(String(200))
    __table_args__ = tenant_args(
        ForeignKeyConstraint(
            ["tenant_id", "application_id"], ["applications" + ".tenant_id", "applications" + ".id"]
        ),
        ForeignKeyConstraint(
            ["tenant_id", "employee_id"], ["employees" + ".tenant_id", "employees" + ".id"]
        ),
        CheckConstraint("owner_type IN ('business','technical')"),
        UniqueConstraint("tenant_id", "application_id", "employee_id", "owner_type"),
    )
