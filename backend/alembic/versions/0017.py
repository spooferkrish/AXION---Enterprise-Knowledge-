"""Frozen PostgreSQL DDL."""

from alembic import op

revision = "0017"
down_revision = "0016"
branch_labels = None
depends_on = None


def upgrade():
    op.execute(
        "\nCREATE TABLE workflows (\n\tname VARCHAR(200) NOT NULL, \n\tdepartment_id UUID NOT NULL, \n\towner_employee_id UUID, \n\tdescription VARCHAR(4000) NOT NULL, \n\tdependency_notes VARCHAR(4000) NOT NULL, \n\ttenant_id UUID NOT NULL, \n\trevision INTEGER NOT NULL, \n\tarchived BOOLEAN NOT NULL, \n\tapproval_status VARCHAR NOT NULL, \n\tfact_metadata JSONB NOT NULL, \n\tid UUID NOT NULL, \n\tcreated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, \n\tupdated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, \n\tPRIMARY KEY (id), \n\tFOREIGN KEY(tenant_id, department_id) REFERENCES departments (tenant_id, id), \n\tFOREIGN KEY(tenant_id, owner_employee_id) REFERENCES employees (tenant_id, id), \n\tUNIQUE (tenant_id, id), \n\tFOREIGN KEY(tenant_id) REFERENCES tenants (id)\n)\n\n"
    )
    op.execute("CREATE INDEX ix_workflows_tenant_id ON workflows (tenant_id)")
    op.execute("ALTER TABLE workflows ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE workflows FORCE ROW LEVEL SECURITY")
    op.execute(
        "CREATE POLICY tenant_boundary ON workflows USING (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid) WITH CHECK (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid)"
    )
    op.execute("GRANT SELECT, INSERT, UPDATE ON workflows TO axion_app")
    op.execute(
        "\nCREATE TABLE workflow_steps (\n\tname VARCHAR(200) NOT NULL, \n\tworkflow_id UUID NOT NULL, \n\tstep_order INTEGER NOT NULL, \n\tresponsible_employee_id UUID, \n\tapproval_type VARCHAR(200) NOT NULL, \n\tapprover_employee_id UUID, \n\tapplication_id UUID, \n\thandoff_notes VARCHAR(4000) NOT NULL, \n\ttenant_id UUID NOT NULL, \n\trevision INTEGER NOT NULL, \n\tarchived BOOLEAN NOT NULL, \n\tapproval_status VARCHAR NOT NULL, \n\tfact_metadata JSONB NOT NULL, \n\tid UUID NOT NULL, \n\tcreated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, \n\tupdated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, \n\tPRIMARY KEY (id), \n\tFOREIGN KEY(tenant_id, workflow_id) REFERENCES workflows (tenant_id, id), \n\tFOREIGN KEY(tenant_id, responsible_employee_id) REFERENCES employees (tenant_id, id), \n\tCHECK (approval_type IN ('none','manager','owner')), \n\tFOREIGN KEY(tenant_id, approver_employee_id) REFERENCES employees (tenant_id, id), \n\tFOREIGN KEY(tenant_id, application_id) REFERENCES applications (tenant_id, id), \n\tUNIQUE (tenant_id, workflow_id, step_order), \n\tCHECK (step_order>0), \n\tUNIQUE (tenant_id, id), \n\tFOREIGN KEY(tenant_id) REFERENCES tenants (id)\n)\n\n"
    )
    op.execute("CREATE INDEX ix_workflow_steps_tenant_id ON workflow_steps (tenant_id)")
    op.execute("ALTER TABLE workflow_steps ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE workflow_steps FORCE ROW LEVEL SECURITY")
    op.execute(
        "CREATE POLICY tenant_boundary ON workflow_steps USING (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid) WITH CHECK (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid)"
    )
    op.execute("GRANT SELECT, INSERT, UPDATE ON workflow_steps TO axion_app")


def downgrade():
    op.drop_table("workflow_steps")
    op.drop_table("workflows")
