from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKeyConstraint, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base, TenantRecord, tenant_args


class Employee(TenantRecord, Base):
    __tablename__ = "employees"
    name: Mapped[str] = mapped_column(String(200))
    employee_code: Mapped[str] = mapped_column(String(100))
    work_email: Mapped[str] = mapped_column(String(320))
    job_title: Mapped[str] = mapped_column(String(200), default="")
    employment_status: Mapped[str] = mapped_column(String(200), default="active")
    manager_id: Mapped[UUID | None] = mapped_column(default=None)
    branch_id: Mapped[UUID | None] = mapped_column(default=None)
    __table_args__ = tenant_args(
        ForeignKeyConstraint(["tenant_id", "manager_id"], ["employees.tenant_id", "employees.id"]),
        CheckConstraint("employment_status IN ('active','inactive','leave')"),
        ForeignKeyConstraint(
            ["tenant_id", "branch_id"], ["branches" + ".tenant_id", "branches" + ".id"]
        ),
        UniqueConstraint("tenant_id", "employee_code"),
        UniqueConstraint("tenant_id", "work_email"),
    )


class DepartmentMember(TenantRecord, Base):
    __tablename__ = "department_members"
    department_id: Mapped[UUID]
    employee_id: Mapped[UUID]
    __table_args__ = tenant_args(
        ForeignKeyConstraint(
            ["tenant_id", "department_id"], ["departments" + ".tenant_id", "departments" + ".id"]
        ),
        ForeignKeyConstraint(
            ["tenant_id", "employee_id"], ["employees" + ".tenant_id", "employees" + ".id"]
        ),
        UniqueConstraint("tenant_id", "department_id", "employee_id"),
    )
