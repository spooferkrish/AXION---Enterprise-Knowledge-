from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKeyConstraint, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base, TenantRecord, tenant_args


class Workflow(TenantRecord, Base):
    __tablename__ = "workflows"
    name: Mapped[str] = mapped_column(String(200))
    department_id: Mapped[UUID]
    owner_employee_id: Mapped[UUID | None] = mapped_column(default=None)
    description: Mapped[str] = mapped_column(String(4000), default="")
    dependency_notes: Mapped[str] = mapped_column(String(4000), default="")
    __table_args__ = tenant_args(
        ForeignKeyConstraint(
            ["tenant_id", "department_id"], ["departments" + ".tenant_id", "departments" + ".id"]
        ),
        ForeignKeyConstraint(
            ["tenant_id", "owner_employee_id"], ["employees" + ".tenant_id", "employees" + ".id"]
        ),
    )


class WorkflowStep(TenantRecord, Base):
    __tablename__ = "workflow_steps"
    name: Mapped[str] = mapped_column(String(200))
    workflow_id: Mapped[UUID]
    step_order: Mapped[int]
    responsible_employee_id: Mapped[UUID | None] = mapped_column(default=None)
    approval_type: Mapped[str] = mapped_column(String(200), default="none")
    approver_employee_id: Mapped[UUID | None] = mapped_column(default=None)
    application_id: Mapped[UUID | None] = mapped_column(default=None)
    handoff_notes: Mapped[str] = mapped_column(String(4000), default="")
    __table_args__ = tenant_args(
        ForeignKeyConstraint(
            ["tenant_id", "workflow_id"], ["workflows" + ".tenant_id", "workflows" + ".id"]
        ),
        ForeignKeyConstraint(
            ["tenant_id", "responsible_employee_id"],
            ["employees" + ".tenant_id", "employees" + ".id"],
        ),
        CheckConstraint("approval_type IN ('none','manager','owner')"),
        ForeignKeyConstraint(
            ["tenant_id", "approver_employee_id"], ["employees" + ".tenant_id", "employees" + ".id"]
        ),
        ForeignKeyConstraint(
            ["tenant_id", "application_id"], ["applications" + ".tenant_id", "applications" + ".id"]
        ),
        UniqueConstraint("tenant_id", "workflow_id", "step_order"),
        CheckConstraint("step_order>0"),
    )
