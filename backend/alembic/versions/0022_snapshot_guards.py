from alembic import op

revision = "0022"
down_revision = "0021"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("REVOKE UPDATE ON dep_versions,dep_facts FROM axion_app")
    op.execute(
        "GRANT UPDATE(approval_status,approved_by_id,approved_at,approval_reason,revision,updated_at) ON dep_versions TO axion_app"
    )
    op.execute("""CREATE FUNCTION guard_dep_snapshot() RETURNS trigger LANGUAGE plpgsql AS $$
    BEGIN
      IF OLD.id IS DISTINCT FROM NEW.id OR OLD.tenant_id IS DISTINCT FROM NEW.tenant_id
        OR OLD.version_number IS DISTINCT FROM NEW.version_number OR OLD.profile_snapshot IS DISTINCT FROM NEW.profile_snapshot
        OR OLD.discovery_run_id IS DISTINCT FROM NEW.discovery_run_id OR OLD.created_at IS DISTINCT FROM NEW.created_at THEN
        RAISE EXCEPTION 'DEP snapshot contents are immutable; create a new version';
      END IF;
      RETURN NEW;
    END $$""")
    op.execute(
        "CREATE TRIGGER immutable_dep_snapshot BEFORE UPDATE ON dep_versions FOR EACH ROW EXECUTE FUNCTION guard_dep_snapshot()"
    )


def downgrade():
    op.execute("DROP TRIGGER immutable_dep_snapshot ON dep_versions")
    op.execute("DROP FUNCTION guard_dep_snapshot()")
    op.execute("GRANT UPDATE ON dep_versions,dep_facts TO axion_app")
