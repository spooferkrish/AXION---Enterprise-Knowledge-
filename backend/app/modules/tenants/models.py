from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKey, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base, Timestamped


class User(Timestamped, Base):
    __tablename__ = "users"
    subject: Mapped[str] = mapped_column(String(255), unique=True)
    email: Mapped[str] = mapped_column(String(320), default="")


class Tenant(Timestamped, Base):
    __tablename__ = "tenants"
    name: Mapped[str] = mapped_column(String(200))
    industry: Mapped[str] = mapped_column(String(200), default="")
    company_size: Mapped[str] = mapped_column(String(100), default="")
    business_model: Mapped[str] = mapped_column(String(500), default="")
    business_needs: Mapped[str] = mapped_column(String(4000), default="")
    headquarters: Mapped[str] = mapped_column(String(500), default="")
    identifier: Mapped[str] = mapped_column(String(200), default="")
    revision: Mapped[int] = mapped_column(default=1)
    fact_metadata: Mapped[dict] = mapped_column(JSONB, default=dict)
    approval_status: Mapped[str] = mapped_column(String(30), default="pending")
    next_dep_version: Mapped[int] = mapped_column(default=1)


class TenantMembership(Timestamped, Base):
    __tablename__ = "tenant_memberships"
    tenant_id: Mapped[UUID] = mapped_column(ForeignKey("tenants.id"), index=True)
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"), index=True)
    role: Mapped[str] = mapped_column(String(20))
    active: Mapped[bool] = mapped_column(default=True)
    __table_args__ = (
        UniqueConstraint("tenant_id", "user_id"),
        CheckConstraint("role IN ('admin','editor','viewer')"),
    )
