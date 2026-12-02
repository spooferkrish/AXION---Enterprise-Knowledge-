from datetime import datetime
from typing import Any
from uuid import UUID

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    String,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base, Timestamped, tenant_args


class DepVersion(Timestamped, Base):
    __tablename__ = "dep_versions"
    tenant_id: Mapped[UUID] = mapped_column(ForeignKey("tenants.id"), index=True)
    discovery_run_id: Mapped[UUID]
    version_number: Mapped[int]
    profile_snapshot: Mapped[dict] = mapped_column(JSONB)
    approval_status: Mapped[str] = mapped_column(String(20), default="pending")
    approved_by_id: Mapped[UUID | None] = mapped_column(default=None)
    approved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    approval_reason: Mapped[str] = mapped_column(String(4000), default="")
    revision: Mapped[int] = mapped_column(default=1)
    __table_args__ = tenant_args(
        UniqueConstraint("tenant_id", "version_number"),
        ForeignKeyConstraint(
            ["tenant_id", "discovery_run_id"], ["discovery_runs.tenant_id", "discovery_runs.id"]
        ),
        ForeignKeyConstraint(
            ["tenant_id", "approved_by_id"],
            ["tenant_memberships.tenant_id", "tenant_memberships.user_id"],
        ),
        CheckConstraint("version_number>0"),
        CheckConstraint("approval_status IN ('pending','approved','rejected')"),
    )


class DepFact(Timestamped, Base):
    __tablename__ = "dep_facts"
    tenant_id: Mapped[UUID] = mapped_column(ForeignKey("tenants.id"), index=True)
    dep_version_id: Mapped[UUID]
    entity_type: Mapped[str] = mapped_column(String(100))
    entity_id: Mapped[UUID]
    field_name: Mapped[str] = mapped_column(String(200))
    value: Mapped[Any] = mapped_column(JSONB, nullable=True)
    source_provenance: Mapped[str] = mapped_column(String(100))
    verification_state: Mapped[str] = mapped_column(String(20))
    owner_employee_id: Mapped[UUID | None] = mapped_column(default=None)
    last_observed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    approval_status: Mapped[str] = mapped_column(String(20))
    confidence: Mapped[float | None] = mapped_column(default=None)
    evidence_note: Mapped[str] = mapped_column(String(4000), default="")
    __table_args__ = tenant_args(
        ForeignKeyConstraint(
            ["tenant_id", "dep_version_id"], ["dep_versions.tenant_id", "dep_versions.id"]
        ),
        ForeignKeyConstraint(
            ["tenant_id", "owner_employee_id"], ["employees.tenant_id", "employees.id"]
        ),
        UniqueConstraint("tenant_id", "dep_version_id", "entity_type", "entity_id", "field_name"),
        CheckConstraint("verification_state IN ('confirmed','inferred','unknown','stale')"),
        CheckConstraint("confidence IS NULL OR (confidence>=0 AND confidence<=1)"),
    )
