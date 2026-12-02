from alembic import op

revision = "0007"
down_revision = "0006"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("ALTER TABLE employees ADD COLUMN manager_id UUID")
    op.execute(
        "ALTER TABLE employees ADD CONSTRAINT manager_tenant_fk FOREIGN KEY (tenant_id,manager_id) REFERENCES employees(tenant_id,id)"
    )


def downgrade():
    op.execute("ALTER TABLE employees DROP COLUMN manager_id")
