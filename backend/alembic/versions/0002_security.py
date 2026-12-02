"""Runtime grants and fail-closed tenant context."""

from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("GRANT USAGE ON SCHEMA public TO axion_app")
    policies = {
        "users": (
            "subject = current_setting('app.subject', true)",
            "subject = current_setting('app.subject', true)",
        ),
        "tenants": (
            "id = NULLIF(current_setting('app.tenant_id', true), '')::uuid",
            "id = NULLIF(current_setting('app.tenant_id', true), '')::uuid",
        ),
        "tenant_memberships": (
            "user_id = NULLIF(current_setting('app.user_id', true), '')::uuid OR tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid",
            "tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid",
        ),
        "audit_events": (
            "tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid",
            "tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid AND actor_id = NULLIF(current_setting('app.user_id', true), '')::uuid",
        ),
    }
    for table, (using, check) in policies.items():
        op.execute(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY")
        op.execute(f"ALTER TABLE {table} FORCE ROW LEVEL SECURITY")
        op.execute(f"CREATE POLICY tenant_boundary ON {table} USING ({using}) WITH CHECK ({check})")
        grants = "SELECT, INSERT" if table == "audit_events" else "SELECT, INSERT, UPDATE"
        op.execute(f"GRANT {grants} ON {table} TO axion_app")


def downgrade():
    for table in ("users", "tenants", "tenant_memberships", "audit_events"):
        op.execute(f"REVOKE ALL ON {table} FROM axion_app")
        op.execute(f"DROP POLICY tenant_boundary ON {table}")
        op.execute(f"ALTER TABLE {table} NO FORCE ROW LEVEL SECURITY")
        op.execute(f"ALTER TABLE {table} DISABLE ROW LEVEL SECURITY")
