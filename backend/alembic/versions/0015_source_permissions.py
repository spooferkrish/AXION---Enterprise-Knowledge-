from alembic import op

revision = "0015"
down_revision = "0014"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("ALTER TABLE resource_permissions ALTER COLUMN application_id DROP NOT NULL")
    op.execute("ALTER TABLE resource_permissions ADD COLUMN data_source_id UUID")
    op.execute(
        "ALTER TABLE resource_permissions ADD CONSTRAINT permission_source_tenant_fk FOREIGN KEY(tenant_id,data_source_id) REFERENCES data_sources(tenant_id,id)"
    )
    op.execute(
        "ALTER TABLE resource_permissions ADD CONSTRAINT one_permission_resource CHECK(num_nonnulls(application_id,data_source_id)=1)"
    )


def downgrade():
    op.execute("ALTER TABLE resource_permissions ALTER COLUMN application_id SET NOT NULL")
    op.execute("ALTER TABLE resource_permissions DROP CONSTRAINT one_permission_resource")
    op.execute("ALTER TABLE resource_permissions DROP COLUMN data_source_id")
