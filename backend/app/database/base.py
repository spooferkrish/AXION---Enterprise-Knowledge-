from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import DateTime, ForeignKey, Integer, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, declared_attr, mapped_column


class Base(DeclarativeBase):
    pass


class Timestamped:
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )


def tenant_args(*constraints):
    return (*constraints, UniqueConstraint("tenant_id", "id"))


class TenantRecord(Timestamped):
    tenant_id: Mapped[UUID] = mapped_column(ForeignKey("tenants.id"), index=True)
    revision: Mapped[int] = mapped_column(Integer, default=1)
    archived: Mapped[bool] = mapped_column(default=False)
    approval_status: Mapped[str] = mapped_column(default="pending")
    fact_metadata: Mapped[dict] = mapped_column(JSONB, default=dict)

    @declared_attr.directive
    def __table_args__(cls):
        return tenant_args()


def serialize(row):
    return {column.key: getattr(row, column.key) for column in row.__table__.columns}
