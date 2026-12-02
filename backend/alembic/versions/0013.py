"""Frozen PostgreSQL DDL."""

from alembic import op

revision = "0013"
down_revision = "0012"
branch_labels = None
depends_on = None


def upgrade():
    op.execute(
        "\nCREATE TABLE resource_permissions (\n\tname VARCHAR(200) NOT NULL, \n\temployee_id UUID, \n\tgroup_id UUID, \n\trole_id UUID, \n\tapplication_id UUID NOT NULL, \n\taccess_model VARCHAR(200) NOT NULL, \n\taccess_level VARCHAR(500) NOT NULL, \n\tconditions JSONB NOT NULL, \n\tactive BOOLEAN NOT NULL, \n\ttenant_id UUID NOT NULL, \n\trevision INTEGER NOT NULL, \n\tarchived BOOLEAN NOT NULL, \n\tapproval_status VARCHAR NOT NULL, \n\tfact_metadata JSONB NOT NULL, \n\tid UUID NOT NULL, \n\tcreated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, \n\tupdated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, \n\tPRIMARY KEY (id), \n\tFOREIGN KEY(tenant_id, employee_id) REFERENCES employees (tenant_id, id), \n\tFOREIGN KEY(tenant_id, group_id) REFERENCES groups (tenant_id, id), \n\tFOREIGN KEY(tenant_id, role_id) REFERENCES enterprise_roles (tenant_id, id), \n\tFOREIGN KEY(tenant_id, application_id) REFERENCES applications (tenant_id, id), \n\tCHECK (access_model IN ('rbac','group_based','abac')), \n\tCHECK (num_nonnulls(employee_id,group_id,role_id)=1), \n\tUNIQUE (tenant_id, id), \n\tFOREIGN KEY(tenant_id) REFERENCES tenants (id)\n)\n\n"
    )
    op.execute("CREATE INDEX ix_resource_permissions_tenant_id ON resource_permissions (tenant_id)")
    op.execute("ALTER TABLE resource_permissions ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE resource_permissions FORCE ROW LEVEL SECURITY")
    op.execute(
        "CREATE POLICY tenant_boundary ON resource_permissions USING (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid) WITH CHECK (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid)"
    )
    op.execute("GRANT SELECT, INSERT, UPDATE ON resource_permissions TO axion_app")


def downgrade():
    op.drop_table("resource_permissions")
