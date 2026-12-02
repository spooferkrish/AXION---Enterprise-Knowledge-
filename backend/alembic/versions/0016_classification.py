from alembic import op

revision = "0016"
down_revision = "0015"
branch_labels = None
depends_on = None


def upgrade():
    op.execute(
        "ALTER TABLE data_sources ADD COLUMN classification VARCHAR(200) NOT NULL DEFAULT 'unknown'"
    )
    op.execute(
        "ALTER TABLE data_sources ADD COLUMN contains_personal_data VARCHAR(200) NOT NULL DEFAULT 'unknown'"
    )
    op.execute(
        "ALTER TABLE data_sources ADD COLUMN retention_days INTEGER CHECK(retention_days>=0)"
    )
    op.execute(
        "ALTER TABLE data_sources ADD COLUMN data_residency VARCHAR(500) NOT NULL DEFAULT ''"
    )
    op.execute(
        "ALTER TABLE data_sources ADD COLUMN deletion_policy VARCHAR(2000) NOT NULL DEFAULT ''"
    )
    op.execute(
        "ALTER TABLE data_sources ADD CONSTRAINT source_classification CHECK(classification IN ('unknown','public','internal','confidential','restricted'))"
    )
    op.execute(
        "ALTER TABLE data_sources ADD CONSTRAINT personal_data_state CHECK(contains_personal_data IN ('unknown','yes','no'))"
    )


def downgrade():
    for column in (
        "classification",
        "contains_personal_data",
        "retention_days",
        "data_residency",
        "deletion_policy",
    ):
        op.execute(f"ALTER TABLE data_sources DROP COLUMN {column}")
