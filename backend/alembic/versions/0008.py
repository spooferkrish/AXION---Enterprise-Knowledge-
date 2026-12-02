"""Frozen PostgreSQL DDL."""

from alembic import op

revision = "0008"
down_revision = "0007"
branch_labels = None
depends_on = None


def upgrade():
    op.execute(
        "\nCREATE TABLE identity_providers (\n\tname VARCHAR(200) NOT NULL, \n\tprovider_type VARCHAR(200) NOT NULL, \n\tdescription VARCHAR(4000) NOT NULL, \n\ttenant_id UUID NOT NULL, \n\trevision INTEGER NOT NULL, \n\tarchived BOOLEAN NOT NULL, \n\tapproval_status VARCHAR NOT NULL, \n\tfact_metadata JSONB NOT NULL, \n\tid UUID NOT NULL, \n\tcreated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, \n\tupdated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, \n\tPRIMARY KEY (id), \n\tCHECK (provider_type IN ('entra','google','keycloak','other')), \n\tUNIQUE (tenant_id, id), \n\tFOREIGN KEY(tenant_id) REFERENCES tenants (id)\n)\n\n"
    )
    op.execute("CREATE INDEX ix_identity_providers_tenant_id ON identity_providers (tenant_id)")
    op.execute("ALTER TABLE identity_providers ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE identity_providers FORCE ROW LEVEL SECURITY")
    op.execute(
        "CREATE POLICY tenant_boundary ON identity_providers USING (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid) WITH CHECK (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid)"
    )
    op.execute("GRANT SELECT, INSERT, UPDATE ON identity_providers TO axion_app")
    op.execute(
        "\nCREATE TABLE identity_accounts (\n\tname VARCHAR(200) NOT NULL, \n\temployee_id UUID NOT NULL, \n\tprovider_id UUID NOT NULL, \n\texternal_subject VARCHAR(500) NOT NULL, \n\taccount_status VARCHAR(200) NOT NULL, \n\ttenant_id UUID NOT NULL, \n\trevision INTEGER NOT NULL, \n\tarchived BOOLEAN NOT NULL, \n\tapproval_status VARCHAR NOT NULL, \n\tfact_metadata JSONB NOT NULL, \n\tid UUID NOT NULL, \n\tcreated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, \n\tupdated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, \n\tPRIMARY KEY (id), \n\tFOREIGN KEY(tenant_id, employee_id) REFERENCES employees (tenant_id, id), \n\tFOREIGN KEY(tenant_id, provider_id) REFERENCES identity_providers (tenant_id, id), \n\tCHECK (account_status IN ('active','disabled')), \n\tUNIQUE (tenant_id, provider_id, external_subject), \n\tUNIQUE (tenant_id, id), \n\tFOREIGN KEY(tenant_id) REFERENCES tenants (id)\n)\n\n"
    )
    op.execute("CREATE INDEX ix_identity_accounts_tenant_id ON identity_accounts (tenant_id)")
    op.execute("ALTER TABLE identity_accounts ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE identity_accounts FORCE ROW LEVEL SECURITY")
    op.execute(
        "CREATE POLICY tenant_boundary ON identity_accounts USING (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid) WITH CHECK (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid)"
    )
    op.execute("GRANT SELECT, INSERT, UPDATE ON identity_accounts TO axion_app")


def downgrade():
    op.drop_table("identity_accounts")
    op.drop_table("identity_providers")
