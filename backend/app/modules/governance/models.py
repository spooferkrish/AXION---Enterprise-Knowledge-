from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKeyConstraint, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base, TenantRecord, tenant_args


class GovernancePolicy(TenantRecord, Base):
    __tablename__ = "governance_policies"
    name: Mapped[str] = mapped_column(String(200))
    policy_type: Mapped[str] = mapped_column(String(200))
    policy_text: Mapped[str] = mapped_column(String(8000))
    owner_employee_id: Mapped[UUID | None] = mapped_column(default=None)
    applies_to_source_id: Mapped[UUID | None] = mapped_column(default=None)
    classification: Mapped[str] = mapped_column(String(200), default="unknown")
    retention_days: Mapped[int | None] = mapped_column(default=None)
    data_residency: Mapped[str] = mapped_column(String(500), default="")
    compliance_frameworks: Mapped[str] = mapped_column(String(2000), default="")
    __table_args__ = tenant_args(
        CheckConstraint(
            "policy_type IN ('security','classification','privacy','retention','residency','compliance','infrastructure')"
        ),
        ForeignKeyConstraint(
            ["tenant_id", "owner_employee_id"], ["employees" + ".tenant_id", "employees" + ".id"]
        ),
        ForeignKeyConstraint(
            ["tenant_id", "applies_to_source_id"],
            ["data_sources" + ".tenant_id", "data_sources" + ".id"],
        ),
        CheckConstraint(
            "classification IN ('unknown','public','internal','confidential','restricted')"
        ),
        CheckConstraint("retention_days>=0"),
    )
