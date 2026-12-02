from alembic import op

revision = "0006"
down_revision = "0005"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("ALTER TABLE departments ADD COLUMN owner_employee_id UUID")
    op.execute(
        "ALTER TABLE departments ADD CONSTRAINT department_owner_tenant_fk FOREIGN KEY (tenant_id,owner_employee_id) REFERENCES employees(tenant_id,id)"
    )


def downgrade():
    op.execute("ALTER TABLE departments DROP COLUMN owner_employee_id")
