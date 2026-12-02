"""Frozen PostgreSQL DDL."""

from alembic import op

revision = "0012"
down_revision = "0011"
branch_labels = None
depends_on = None


def upgrade():
    op.execute(
        "\nCREATE TABLE integrations (\n\tname VARCHAR(200) NOT NULL, \n\tapplication_id UUID NOT NULL, \n\tconnector_type VARCHAR(200) NOT NULL, \n\tconsent_status VARCHAR(30) NOT NULL, \n\thealth_status VARCHAR(30) NOT NULL, \n\ttenant_id UUID NOT NULL, \n\trevision INTEGER NOT NULL, \n\tarchived BOOLEAN NOT NULL, \n\tapproval_status VARCHAR NOT NULL, \n\tfact_metadata JSONB NOT NULL, \n\tid UUID NOT NULL, \n\tcreated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, \n\tupdated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, \n\tPRIMARY KEY (id), \n\tFOREIGN KEY(tenant_id, application_id) REFERENCES applications (tenant_id, id), \n\tUNIQUE (tenant_id, id), \n\tFOREIGN KEY(tenant_id) REFERENCES tenants (id)\n)\n\n"
    )
    op.execute("CREATE INDEX ix_integrations_tenant_id ON integrations (tenant_id)")
    op.execute("ALTER TABLE integrations ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE integrations FORCE ROW LEVEL SECURITY")
    op.execute(
        "CREATE POLICY tenant_boundary ON integrations USING (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid) WITH CHECK (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid)"
    )
    op.execute("GRANT SELECT, INSERT, UPDATE ON integrations TO axion_app")


def downgrade():
    op.drop_table("integrations")
