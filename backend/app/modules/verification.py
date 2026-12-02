from app.modules.discovery import resources
from app.modules.tenants.models import Tenant
from app.modules.tenants.schemas import CompanyInput


def fact_keys(row):
    if isinstance(row, Tenant):
        return list(CompanyInput.model_fields)
    return next(
        list(spec.schema.model_fields) for spec in resources.values() if isinstance(row, spec.model)
    )


def verification_state(row):
    states = {
        row.fact_metadata.get(key, {}).get("verification_state", "unknown")
        for key in fact_keys(row)
    }
    for state in ("stale", "unknown", "inferred"):
        if state in states:
            return state
    return "confirmed" if states == {"confirmed"} else "unknown"
