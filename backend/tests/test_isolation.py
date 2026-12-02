from uuid import uuid4

import pytest
from app.database.context import set_context
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError
from sqlalchemy.orm import Session


def test_runtime_has_no_rls_bypass(runtime_engine):
    with runtime_engine.connect() as conn:
        row = conn.execute(
            text("SELECT rolsuper, rolbypassrls FROM pg_roles WHERE rolname=current_user")
        ).one()
        assert row == (False, False)
        assert conn.scalar(text("SELECT count(*) FROM tenants")) == 0


def test_transaction_context_does_not_leak(runtime_engine):
    tenant = uuid4()
    with Session(runtime_engine) as session:
        with session.begin():
            set_context(session, tenant_id=tenant)
            assert session.scalar(text("SELECT current_setting('app.tenant_id')")) == str(tenant)
        with session.begin():
            assert not session.scalar(text("SELECT current_setting('app.tenant_id', true)"))


def test_cross_tenant_insert_denied(runtime_engine):
    with Session(runtime_engine) as session, pytest.raises(DBAPIError):
        with session.begin():
            set_context(session, tenant_id=uuid4())
            session.execute(
                text(
                    "INSERT INTO tenants(id,name,industry,company_size,business_model,business_needs,headquarters,identifier,revision,next_dep_version) VALUES (:id,'blocked','','','','','','',1,1)"
                ),
                {"id": uuid4()},
            )
