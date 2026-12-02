"""Frozen PostgreSQL DDL."""

from alembic import op

revision = "0020"
down_revision = "0019"
branch_labels = None
depends_on = None


def upgrade():
    op.execute(
        "\nCREATE TABLE discovery_runs (\n\ttenant_id UUID NOT NULL, \n\tactor_id UUID NOT NULL, \n\tstatus VARCHAR(20) NOT NULL, \n\tstarted_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, \n\tcompleted_at TIMESTAMP WITH TIME ZONE, \n\treport JSONB NOT NULL, \n\terror_message VARCHAR(500) NOT NULL, \n\tid UUID NOT NULL, \n\tcreated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, \n\tupdated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, \n\tPRIMARY KEY (id), \n\tCHECK (status IN ('running','completed','failed')), \n\tUNIQUE (tenant_id, id), \n\tFOREIGN KEY(tenant_id) REFERENCES tenants (id), \n\tFOREIGN KEY(actor_id) REFERENCES users (id)\n)\n\n"
    )
    op.execute("CREATE INDEX ix_discovery_runs_tenant_id ON discovery_runs (tenant_id)")
    op.execute("ALTER TABLE discovery_runs ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE discovery_runs FORCE ROW LEVEL SECURITY")
    op.execute(
        "CREATE POLICY tenant_boundary ON discovery_runs USING (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid) WITH CHECK (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid)"
    )
    op.execute("GRANT SELECT, INSERT, UPDATE ON discovery_runs TO axion_app")


def downgrade():
    op.drop_table("discovery_runs")
