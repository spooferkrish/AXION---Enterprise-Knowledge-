"""Freeze current table DDL into a reviewable, immutable Alembic migration."""
import argparse
from pathlib import Path
from sqlalchemy.dialects import postgresql
from sqlalchemy.schema import CreateIndex, CreateTable
from app.database.base import Base
from app.modules.tenants import models  # noqa: F401
from app import audit  # noqa: F401

parser = argparse.ArgumentParser()
parser.add_argument("revision")
parser.add_argument("previous")
parser.add_argument("tables", nargs="+")
args = parser.parse_args()
dialect = postgresql.dialect()
tables = [table for table in Base.metadata.sorted_tables if table.name in args.tables]
assert {t.name for t in tables} == set(args.tables), "Unknown table"
statements = []
for table in tables:
    statements.append(str(CreateTable(table).compile(dialect=dialect)))
    statements.extend(str(CreateIndex(i).compile(dialect=dialect)) for i in table.indexes)
content = '"""Frozen PostgreSQL schema; do not derive historical DDL from live models."""\nfrom alembic import op\n'
content += f"revision = {args.revision!r}\ndown_revision = {None if args.previous == 'none' else args.previous!r}\nbranch_labels = None\ndepends_on = None\n\ndef upgrade():\n"
content += "".join(f"    op.execute({sql!r})\n" for sql in statements)
content += "\ndef downgrade():\n"
content += "".join(f"    op.drop_table({table.name!r})\n" for table in reversed(tables))
Path(f"alembic/versions/{args.revision}.py").parent.mkdir(parents=True, exist_ok=True)
Path(f"alembic/versions/{args.revision}.py").write_text(content, encoding="utf-8")
print("Frozen:", ", ".join(t.name for t in tables))
