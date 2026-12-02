"""Frozen PostgreSQL DDL."""

from alembic import op

revision = "0010"
down_revision = "0009"
branch_labels = None
depends_on = None


def upgrade():
    op.execute(
        "\nCREATE TABLE enterprise_roles (\n\tname VARCHAR(200) NOT NULL, \n\tdescription VARCHAR(4000) NOT NULL, \n\tprovider_id UUID, \n\ttenant_id UUID NOT NULL, \n\trevision INTEGER NOT NULL, \n\tarchived BOOLEAN NOT NULL, \n\tapproval_status VARCHAR NOT NULL, \n\tfact_metadata JSONB NOT NULL, \n\tid UUID NOT NULL, \n\tcreated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, \n\tupdated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, \n\tPRIMARY KEY (id), \n\tFOREIGN KEY(tenant_id, provider_id) REFERENCES identity_providers (tenant_id, id), \n\tUNIQUE (tenant_id, id), \n\tFOREIGN KEY(tenant_id) REFERENCES tenants (id)\n)\n\n"
    )
    op.execute("CREATE INDEX ix_enterprise_roles_tenant_id ON enterprise_roles (tenant_id)")
    op.execute("ALTER TABLE enterprise_roles ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE enterprise_roles FORCE ROW LEVEL SECURITY")
    op.execute(
        "CREATE POLICY tenant_boundary ON enterprise_roles USING (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid) WITH CHECK (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid)"
    )
    op.execute("GRANT SELECT, INSERT, UPDATE ON enterprise_roles TO axion_app")
    op.execute(
        "\nCREATE TABLE enterprise_role_assignments (\n\trole_id UUID NOT NULL, \n\temployee_id UUID, \n\tgroup_id UUID, \n\ttenant_id UUID NOT NULL, \n\trevision INTEGER NOT NULL, \n\tarchived BOOLEAN NOT NULL, \n\tapproval_status VARCHAR NOT NULL, \n\tfact_metadata JSONB NOT NULL, \n\tid UUID NOT NULL, \n\tcreated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, \n\tupdated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, \n\tPRIMARY KEY (id), \n\tFOREIGN KEY(tenant_id, role_id) REFERENCES enterprise_roles (tenant_id, id), \n\tFOREIGN KEY(tenant_id, employee_id) REFERENCES employees (tenant_id, id), \n\tFOREIGN KEY(tenant_id, group_id) REFERENCES groups (tenant_id, id), \n\tCHECK (num_nonnulls(employee_id,group_id)=1), \n\tUNIQUE (tenant_id, id), \n\tFOREIGN KEY(tenant_id) REFERENCES tenants (id)\n)\n\n"
    )
    op.execute(
        "CREATE INDEX ix_enterprise_role_assignments_tenant_id ON enterprise_role_assignments (tenant_id)"
    )
    op.execute("ALTER TABLE enterprise_role_assignments ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE enterprise_role_assignments FORCE ROW LEVEL SECURITY")
    op.execute(
        "CREATE POLICY tenant_boundary ON enterprise_role_assignments USING (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid) WITH CHECK (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid)"
    )
    op.execute("GRANT SELECT, INSERT, UPDATE ON enterprise_role_assignments TO axion_app")


def downgrade():
    op.drop_table("enterprise_role_assignments")
    op.drop_table("enterprise_roles")
