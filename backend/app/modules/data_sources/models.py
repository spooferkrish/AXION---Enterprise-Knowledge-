from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKeyConstraint, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base, TenantRecord, tenant_args


class DataSource(TenantRecord, Base):
    __tablename__ = "data_sources"
    name: Mapped[str] = mapped_column(String(200))
    source_type: Mapped[str] = mapped_column(String(200))
    application_id: Mapped[UUID | None] = mapped_column(default=None)
    owner_employee_id: Mapped[UUID | None] = mapped_column(default=None)
    location_description: Mapped[str] = mapped_column(String(2000), default="")
    classification: Mapped[str] = mapped_column(String(200), default="unknown")
    contains_personal_data: Mapped[str] = mapped_column(String(200), default="unknown")
    retention_days: Mapped[int | None] = mapped_column(default=None)
    data_residency: Mapped[str] = mapped_column(String(500), default="")
    deletion_policy: Mapped[str] = mapped_column(String(2000), default="")
    __table_args__ = tenant_args(
        CheckConstraint(
            "source_type IN ('database','document','email','messaging','repository','other')"
        ),
        ForeignKeyConstraint(
            ["tenant_id", "application_id"], ["applications" + ".tenant_id", "applications" + ".id"]
        ),
        ForeignKeyConstraint(
            ["tenant_id", "owner_employee_id"], ["employees" + ".tenant_id", "employees" + ".id"]
        ),
        CheckConstraint(
            "classification IN ('unknown','public','internal','confidential','restricted')"
        ),
        CheckConstraint("contains_personal_data IN ('unknown','yes','no')"),
    )
