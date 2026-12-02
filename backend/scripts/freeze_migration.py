"""Freeze current table DDL into an immutable Alembic migration."""

import argparse
from pathlib import Path

from app import audit  # noqa: F401
from app.database.base import Base
from app.modules import catalog  # noqa: F401
from app.modules.tenants import models  # noqa: F401
from sqlalchemy.dialects import postgresql
from sqlalchemy.schema import CreateIndex, CreateTable

parser = argparse.ArgumentParser()
parser.add_argument("revision")
parser.add_argument("previous")
parser.add_argument("tables", nargs="+")
args = parser.parse_args()
dialect = postgresql.dialect()
tables = [t for t in Base.metadata.sorted_tables if t.name in args.tables]
assert {t.name for t in tables} == set(args.tables), "Unknown table"
statements = []
for table in tables:
    statements.append(str(CreateTable(table).compile(dialect=dialect)))
    statements.extend(str(CreateIndex(i).compile(dialect=dialect)) for i in table.indexes)
    if "tenant_id" in table.c:
        name = table.name
        condition = "tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid"
        statements.extend(
            [
                f"ALTER TABLE {name} ENABLE ROW LEVEL SECURITY",
                f"ALTER TABLE {name} FORCE ROW LEVEL SECURITY",
                f"CREATE POLICY tenant_boundary ON {name} USING ({condition}) WITH CHECK ({condition})",
                f"GRANT SELECT, INSERT, UPDATE ON {name} TO axion_app",
            ]
        )
content = '"""Frozen PostgreSQL DDL."""\nfrom alembic import op\n'
previous = None if args.previous == "none" else args.previous
content += f"revision={args.revision!r}\ndown_revision={previous!r}\nbranch_labels=None\ndepends_on=None\n\ndef upgrade():\n"
content += "".join(f"    op.execute({sql!r})\n" for sql in statements)
content += "\ndef downgrade():\n"
content += "".join(f"    op.drop_table({t.name!r})\n" for t in reversed(tables))
Path("alembic/versions").mkdir(parents=True, exist_ok=True)
Path(f"alembic/versions/{args.revision}.py").write_text(content, encoding="utf-8")
print("Frozen:", ", ".join(t.name for t in tables))
