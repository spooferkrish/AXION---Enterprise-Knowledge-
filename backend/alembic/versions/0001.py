"""Frozen PostgreSQL schema; do not derive historical DDL from live models."""

from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.execute(
        "\nCREATE TABLE tenants (\n\tname VARCHAR(200) NOT NULL, \n\tindustry VARCHAR(200) NOT NULL, \n\tcompany_size VARCHAR(100) NOT NULL, \n\tbusiness_model VARCHAR(500) NOT NULL, \n\tbusiness_needs VARCHAR(4000) NOT NULL, \n\theadquarters VARCHAR(500) NOT NULL, \n\tidentifier VARCHAR(200) NOT NULL, \n\trevision INTEGER NOT NULL, \n\tnext_dep_version INTEGER NOT NULL, \n\tid UUID NOT NULL, \n\tcreated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, \n\tupdated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, \n\tPRIMARY KEY (id)\n)\n\n"
    )
    op.execute(
        "\nCREATE TABLE users (\n\tsubject VARCHAR(255) NOT NULL, \n\temail VARCHAR(320) NOT NULL, \n\tid UUID NOT NULL, \n\tcreated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, \n\tupdated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, \n\tPRIMARY KEY (id), \n\tUNIQUE (subject)\n)\n\n"
    )
    op.execute(
        "\nCREATE TABLE audit_events (\n\tid UUID NOT NULL, \n\ttenant_id UUID NOT NULL, \n\tactor_id UUID NOT NULL, \n\taction VARCHAR(100) NOT NULL, \n\tresource_type VARCHAR(100) NOT NULL, \n\tresource_id UUID NOT NULL, \n\tdetails JSONB NOT NULL, \n\tcreated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, \n\tPRIMARY KEY (id), \n\tFOREIGN KEY(tenant_id) REFERENCES tenants (id), \n\tFOREIGN KEY(actor_id) REFERENCES users (id)\n)\n\n"
    )
    op.execute("CREATE INDEX ix_audit_events_tenant_id ON audit_events (tenant_id)")
    op.execute(
        "\nCREATE TABLE tenant_memberships (\n\ttenant_id UUID NOT NULL, \n\tuser_id UUID NOT NULL, \n\trole VARCHAR(20) NOT NULL, \n\tactive BOOLEAN NOT NULL, \n\tid UUID NOT NULL, \n\tcreated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, \n\tupdated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, \n\tPRIMARY KEY (id), \n\tUNIQUE (tenant_id, user_id), \n\tCHECK (role IN ('admin','editor','viewer')), \n\tFOREIGN KEY(tenant_id) REFERENCES tenants (id), \n\tFOREIGN KEY(user_id) REFERENCES users (id)\n)\n\n"
    )
    op.execute("CREATE INDEX ix_tenant_memberships_user_id ON tenant_memberships (user_id)")
    op.execute("CREATE INDEX ix_tenant_memberships_tenant_id ON tenant_memberships (tenant_id)")


def downgrade():
    op.drop_table("tenant_memberships")
    op.drop_table("audit_events")
    op.drop_table("users")
    op.drop_table("tenants")
