"""Frozen PostgreSQL DDL."""

from alembic import op

revision = "0021"
down_revision = "0020"
branch_labels = None
depends_on = None


def upgrade():
    op.execute(
        "\nCREATE TABLE dep_versions (\n\ttenant_id UUID NOT NULL, \n\tdiscovery_run_id UUID NOT NULL, \n\tversion_number INTEGER NOT NULL, \n\tprofile_snapshot JSONB NOT NULL, \n\tapproval_status VARCHAR(20) NOT NULL, \n\tapproved_by_id UUID, \n\tapproved_at TIMESTAMP WITH TIME ZONE, \n\tapproval_reason VARCHAR(4000) NOT NULL, \n\trevision INTEGER NOT NULL, \n\tid UUID NOT NULL, \n\tcreated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, \n\tupdated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, \n\tPRIMARY KEY (id), \n\tUNIQUE (tenant_id, version_number), \n\tFOREIGN KEY(tenant_id, discovery_run_id) REFERENCES discovery_runs (tenant_id, id), \n\tFOREIGN KEY(tenant_id, approved_by_id) REFERENCES tenant_memberships (tenant_id, user_id), \n\tCHECK (version_number>0), \n\tCHECK (approval_status IN ('pending','approved','rejected')), \n\tUNIQUE (tenant_id, id), \n\tFOREIGN KEY(tenant_id) REFERENCES tenants (id)\n)\n\n"
    )
    op.execute("CREATE INDEX ix_dep_versions_tenant_id ON dep_versions (tenant_id)")
    op.execute("ALTER TABLE dep_versions ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE dep_versions FORCE ROW LEVEL SECURITY")
    op.execute(
        "CREATE POLICY tenant_boundary ON dep_versions USING (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid) WITH CHECK (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid)"
    )
    op.execute("GRANT SELECT, INSERT, UPDATE ON dep_versions TO axion_app")
    op.execute(
        "\nCREATE TABLE dep_facts (\n\ttenant_id UUID NOT NULL, \n\tdep_version_id UUID NOT NULL, \n\tentity_type VARCHAR(100) NOT NULL, \n\tentity_id UUID NOT NULL, \n\tfield_name VARCHAR(200) NOT NULL, \n\tvalue JSONB, \n\tsource_provenance VARCHAR(100) NOT NULL, \n\tverification_state VARCHAR(20) NOT NULL, \n\towner_employee_id UUID, \n\tlast_observed_at TIMESTAMP WITH TIME ZONE, \n\tapproval_status VARCHAR(20) NOT NULL, \n\tconfidence DOUBLE PRECISION, \n\tevidence_note VARCHAR(4000) NOT NULL, \n\tid UUID NOT NULL, \n\tcreated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, \n\tupdated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, \n\tPRIMARY KEY (id), \n\tFOREIGN KEY(tenant_id, dep_version_id) REFERENCES dep_versions (tenant_id, id), \n\tFOREIGN KEY(tenant_id, owner_employee_id) REFERENCES employees (tenant_id, id), \n\tUNIQUE (tenant_id, dep_version_id, entity_type, entity_id, field_name), \n\tCHECK (verification_state IN ('confirmed','inferred','unknown','stale')), \n\tCHECK (confidence IS NULL OR (confidence>=0 AND confidence<=1)), \n\tUNIQUE (tenant_id, id), \n\tFOREIGN KEY(tenant_id) REFERENCES tenants (id)\n)\n\n"
    )
    op.execute("CREATE INDEX ix_dep_facts_tenant_id ON dep_facts (tenant_id)")
    op.execute("ALTER TABLE dep_facts ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE dep_facts FORCE ROW LEVEL SECURITY")
    op.execute(
        "CREATE POLICY tenant_boundary ON dep_facts USING (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid) WITH CHECK (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid)"
    )
    op.execute("GRANT SELECT, INSERT, UPDATE ON dep_facts TO axion_app")


def downgrade():
    op.drop_table("dep_facts")
    op.drop_table("dep_versions")
