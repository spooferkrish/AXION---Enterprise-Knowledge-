"""Frozen PostgreSQL DDL."""

from alembic import op

revision = "0018"
down_revision = "0017"
branch_labels = None
depends_on = None


def upgrade():
    op.execute(
        "\nCREATE TABLE governance_policies (\n\tname VARCHAR(200) NOT NULL, \n\tpolicy_type VARCHAR(200) NOT NULL, \n\tpolicy_text VARCHAR(8000) NOT NULL, \n\towner_employee_id UUID, \n\tapplies_to_source_id UUID, \n\tclassification VARCHAR(200) NOT NULL, \n\tretention_days INTEGER, \n\tdata_residency VARCHAR(500) NOT NULL, \n\tcompliance_frameworks VARCHAR(2000) NOT NULL, \n\ttenant_id UUID NOT NULL, \n\trevision INTEGER NOT NULL, \n\tarchived BOOLEAN NOT NULL, \n\tapproval_status VARCHAR NOT NULL, \n\tfact_metadata JSONB NOT NULL, \n\tid UUID NOT NULL, \n\tcreated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, \n\tupdated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, \n\tPRIMARY KEY (id), \n\tCHECK (policy_type IN ('security','classification','privacy','retention','residency','compliance','infrastructure')), \n\tFOREIGN KEY(tenant_id, owner_employee_id) REFERENCES employees (tenant_id, id), \n\tFOREIGN KEY(tenant_id, applies_to_source_id) REFERENCES data_sources (tenant_id, id), \n\tCHECK (classification IN ('unknown','public','internal','confidential','restricted')), \n\tCHECK (retention_days>=0), \n\tUNIQUE (tenant_id, id), \n\tFOREIGN KEY(tenant_id) REFERENCES tenants (id)\n)\n\n"
    )
    op.execute("CREATE INDEX ix_governance_policies_tenant_id ON governance_policies (tenant_id)")
    op.execute("ALTER TABLE governance_policies ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE governance_policies FORCE ROW LEVEL SECURITY")
    op.execute(
        "CREATE POLICY tenant_boundary ON governance_policies USING (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid) WITH CHECK (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid)"
    )
    op.execute("GRANT SELECT, INSERT, UPDATE ON governance_policies TO axion_app")


def downgrade():
    op.drop_table("governance_policies")
