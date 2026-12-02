"""Frozen PostgreSQL DDL."""

from alembic import op

revision = "0014"
down_revision = "0013"
branch_labels = None
depends_on = None


def upgrade():
    op.execute(
        "\nCREATE TABLE data_sources (\n\tname VARCHAR(200) NOT NULL, \n\tsource_type VARCHAR(200) NOT NULL, \n\tapplication_id UUID, \n\towner_employee_id UUID, \n\tlocation_description VARCHAR(2000) NOT NULL, \n\ttenant_id UUID NOT NULL, \n\trevision INTEGER NOT NULL, \n\tarchived BOOLEAN NOT NULL, \n\tapproval_status VARCHAR NOT NULL, \n\tfact_metadata JSONB NOT NULL, \n\tid UUID NOT NULL, \n\tcreated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, \n\tupdated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, \n\tPRIMARY KEY (id), \n\tCHECK (source_type IN ('database','document','email','messaging','repository','other')), \n\tFOREIGN KEY(tenant_id, application_id) REFERENCES applications (tenant_id, id), \n\tFOREIGN KEY(tenant_id, owner_employee_id) REFERENCES employees (tenant_id, id), \n\tUNIQUE (tenant_id, id), \n\tFOREIGN KEY(tenant_id) REFERENCES tenants (id)\n)\n\n"
    )
    op.execute("CREATE INDEX ix_data_sources_tenant_id ON data_sources (tenant_id)")
    op.execute("ALTER TABLE data_sources ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE data_sources FORCE ROW LEVEL SECURITY")
    op.execute(
        "CREATE POLICY tenant_boundary ON data_sources USING (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid) WITH CHECK (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid)"
    )
    op.execute("GRANT SELECT, INSERT, UPDATE ON data_sources TO axion_app")


def downgrade():
    op.drop_table("data_sources")
