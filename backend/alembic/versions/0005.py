"""Frozen PostgreSQL DDL."""

from alembic import op

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade():
    op.execute(
        "\nCREATE TABLE employees (\n\tname VARCHAR(200) NOT NULL, \n\temployee_code VARCHAR(100) NOT NULL, \n\twork_email VARCHAR(320) NOT NULL, \n\tjob_title VARCHAR(200) NOT NULL, \n\temployment_status VARCHAR(200) NOT NULL, \n\tbranch_id UUID, \n\ttenant_id UUID NOT NULL, \n\trevision INTEGER NOT NULL, \n\tarchived BOOLEAN NOT NULL, \n\tapproval_status VARCHAR NOT NULL, \n\tfact_metadata JSONB NOT NULL, \n\tid UUID NOT NULL, \n\tcreated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, \n\tupdated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, \n\tPRIMARY KEY (id), \n\tCHECK (employment_status IN ('active','inactive','leave')), \n\tFOREIGN KEY(tenant_id, branch_id) REFERENCES branches (tenant_id, id), \n\tUNIQUE (tenant_id, employee_code), \n\tUNIQUE (tenant_id, work_email), \n\tUNIQUE (tenant_id, id), \n\tFOREIGN KEY(tenant_id) REFERENCES tenants (id)\n)\n\n"
    )
    op.execute("CREATE INDEX ix_employees_tenant_id ON employees (tenant_id)")
    op.execute("ALTER TABLE employees ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE employees FORCE ROW LEVEL SECURITY")
    op.execute(
        "CREATE POLICY tenant_boundary ON employees USING (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid) WITH CHECK (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid)"
    )
    op.execute("GRANT SELECT, INSERT, UPDATE ON employees TO axion_app")
    op.execute(
        "\nCREATE TABLE department_members (\n\tdepartment_id UUID NOT NULL, \n\temployee_id UUID NOT NULL, \n\ttenant_id UUID NOT NULL, \n\trevision INTEGER NOT NULL, \n\tarchived BOOLEAN NOT NULL, \n\tapproval_status VARCHAR NOT NULL, \n\tfact_metadata JSONB NOT NULL, \n\tid UUID NOT NULL, \n\tcreated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, \n\tupdated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, \n\tPRIMARY KEY (id), \n\tFOREIGN KEY(tenant_id, department_id) REFERENCES departments (tenant_id, id), \n\tFOREIGN KEY(tenant_id, employee_id) REFERENCES employees (tenant_id, id), \n\tUNIQUE (tenant_id, department_id, employee_id), \n\tUNIQUE (tenant_id, id), \n\tFOREIGN KEY(tenant_id) REFERENCES tenants (id)\n)\n\n"
    )
    op.execute("CREATE INDEX ix_department_members_tenant_id ON department_members (tenant_id)")
    op.execute("ALTER TABLE department_members ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE department_members FORCE ROW LEVEL SECURITY")
    op.execute(
        "CREATE POLICY tenant_boundary ON department_members USING (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid) WITH CHECK (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid)"
    )
    op.execute("GRANT SELECT, INSERT, UPDATE ON department_members TO axion_app")


def downgrade():
    op.drop_table("department_members")
    op.drop_table("employees")
