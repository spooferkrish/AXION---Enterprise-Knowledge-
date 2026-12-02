from uuid import uuid4

from app.audit import record
from app.database.context import set_context
from app.modules.discovery import facts

from .models import Tenant, TenantMembership


def create_company(session, user, body):
    tenant_id = uuid4()
    set_context(session, tenant_id=tenant_id)
    tenant = Tenant(id=tenant_id, **body.model_dump(), fact_metadata=facts(body.model_dump()))
    session.add(tenant)
    session.flush()
    session.add(TenantMembership(tenant_id=tenant.id, user_id=user.id, role="admin"))
    record(session, user.id, tenant.id, "workspace.created", "tenants", tenant.id)
    session.flush()
    return tenant
