from alembic import op

revision = "0019"
down_revision = "0018"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("ALTER TABLE tenants ADD COLUMN fact_metadata JSONB NOT NULL DEFAULT '{}'::jsonb")
    op.execute(
        "ALTER TABLE tenants ADD COLUMN approval_status VARCHAR(30) NOT NULL DEFAULT 'pending'"
    )
    op.execute(
        "ALTER TABLE tenants ADD CONSTRAINT company_approval_state CHECK(approval_status IN ('pending','approved','rejected'))"
    )


def downgrade():
    op.execute("ALTER TABLE tenants DROP COLUMN fact_metadata")
    op.execute("ALTER TABLE tenants DROP COLUMN approval_status")
