from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKeyConstraint, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base, TenantRecord, tenant_args


class IdentityProvider(TenantRecord, Base):
    __tablename__ = "identity_providers"
    name: Mapped[str] = mapped_column(String(200))
    provider_type: Mapped[str] = mapped_column(String(200), default="other")
    description: Mapped[str] = mapped_column(String(4000), default="")
    __table_args__ = tenant_args(
        CheckConstraint("provider_type IN ('entra','google','keycloak','other')")
    )


class IdentityAccount(TenantRecord, Base):
    __tablename__ = "identity_accounts"
    name: Mapped[str] = mapped_column(String(200))
    employee_id: Mapped[UUID]
    provider_id: Mapped[UUID]
    external_subject: Mapped[str] = mapped_column(String(500))
    account_status: Mapped[str] = mapped_column(String(200), default="active")
    __table_args__ = tenant_args(
        ForeignKeyConstraint(
            ["tenant_id", "employee_id"], ["employees" + ".tenant_id", "employees" + ".id"]
        ),
        ForeignKeyConstraint(
            ["tenant_id", "provider_id"],
            ["identity_providers" + ".tenant_id", "identity_providers" + ".id"],
        ),
        CheckConstraint("account_status IN ('active','disabled')"),
        UniqueConstraint("tenant_id", "provider_id", "external_subject"),
    )
