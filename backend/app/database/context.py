from uuid import UUID

from sqlalchemy import text


def set_context(
    session,
    *,
    user_id: UUID | None = None,
    tenant_id: UUID | None = None,
    subject: str | None = None,
):
    for key, value in (("user_id", user_id), ("tenant_id", tenant_id), ("subject", subject)):
        if value is not None:
            session.execute(
                text("SELECT set_config(:key, :value, true)"),
                {"key": "app." + key, "value": str(value)},
            )
