"""Frozen PostgreSQL DDL."""

from alembic import op

revision = "0011"
down_revision = "0010"
branch_labels = None
depends_on = None


def upgrade():
    op.execute(
        "\nCREATE TABLE applications (\n\tname VARCHAR(200) NOT NULL, \n\tvendor VARCHAR(200) NOT NULL, \n\tcategory VARCHAR(200) NOT NULL, \n\tdepartment_id UUID, \n\tdeployment_type VARCHAR(200) NOT NULL, \n\thosting_description VARCHAR(2000) NOT NULL, \n\tapi_available BOOLEAN NOT NULL, \n\tlifecycle_status VARCHAR(200) NOT NULL, \n\ttenant_id UUID NOT NULL, \n\trevision INTEGER NOT NULL, \n\tarchived BOOLEAN NOT NULL, \n\tapproval_status VARCHAR NOT NULL, \n\tfact_metadata JSONB NOT NULL, \n\tid UUID NOT NULL, \n\tcreated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, \n\tupdated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, \n\tPRIMARY KEY (id), \n\tFOREIGN KEY(tenant_id, department_id) REFERENCES departments (tenant_id, id), \n\tCHECK (deployment_type IN ('saas','on_premises','hybrid')), \n\tCHECK (lifecycle_status IN ('active','deprecated','retired')), \n\tUNIQUE (tenant_id, id), \n\tFOREIGN KEY(tenant_id) REFERENCES tenants (id)\n)\n\n"
    )
    op.execute("CREATE INDEX ix_applications_tenant_id ON applications (tenant_id)")
    op.execute("ALTER TABLE applications ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE applications FORCE ROW LEVEL SECURITY")
    op.execute(
        "CREATE POLICY tenant_boundary ON applications USING (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid) WITH CHECK (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid)"
    )
    op.execute("GRANT SELECT, INSERT, UPDATE ON applications TO axion_app")
    op.execute(
        "\nCREATE TABLE application_owners (\n\tapplication_id UUID NOT NULL, \n\temployee_id UUID NOT NULL, \n\towner_type VARCHAR(200) NOT NULL, \n\ttenant_id UUID NOT NULL, \n\trevision INTEGER NOT NULL, \n\tarchived BOOLEAN NOT NULL, \n\tapproval_status VARCHAR NOT NULL, \n\tfact_metadata JSONB NOT NULL, \n\tid UUID NOT NULL, \n\tcreated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, \n\tupdated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, \n\tPRIMARY KEY (id), \n\tFOREIGN KEY(tenant_id, application_id) REFERENCES applications (tenant_id, id), \n\tFOREIGN KEY(tenant_id, employee_id) REFERENCES employees (tenant_id, id), \n\tCHECK (owner_type IN ('business','technical')), \n\tUNIQUE (tenant_id, application_id, employee_id, owner_type), \n\tUNIQUE (tenant_id, id), \n\tFOREIGN KEY(tenant_id) REFERENCES tenants (id)\n)\n\n"
    )
    op.execute("CREATE INDEX ix_application_owners_tenant_id ON application_owners (tenant_id)")
    op.execute("ALTER TABLE application_owners ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE application_owners FORCE ROW LEVEL SECURITY")
    op.execute(
        "CREATE POLICY tenant_boundary ON application_owners USING (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid) WITH CHECK (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid)"
    )
    op.execute("GRANT SELECT, INSERT, UPDATE ON application_owners TO axion_app")


def downgrade():
    op.drop_table("application_owners")
    op.drop_table("applications")
