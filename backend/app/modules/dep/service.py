import logging
from datetime import datetime
from uuid import UUID

from fastapi.encoders import jsonable_encoder
from sqlalchemy import insert

from app.audit import record
from app.core.permissions import lock_workspace
from app.database.base import serialize
from app.modules.reporting import analyze_inventory, collect_inventory
from app.modules.runs.service import finish_run, start_run
from app.modules.verification import fact_keys

from .models import DepFact, DepVersion
from .schemas import DigitalEnvironmentProfile


def build_document(tenant, inventory, number, report, run_id):
    data = {
        kind: [jsonable_encoder(serialize(row)) for row in rows] for kind, rows in inventory.items()
    }
    company = jsonable_encoder(serialize(tenant))
    company.pop("next_dep_version", None)
    applications = []
    for application in data["applications"]:
        applications.append(
            application
            | {
                "owners": [
                    r
                    for r in data["application-owners"]
                    if r["application_id"] == application["id"]
                ],
                "integration_requests": [
                    r for r in data["integrations"] if r["application_id"] == application["id"]
                ],
            }
        )
    workflows = []
    for workflow in data["workflows"]:
        steps = sorted(
            (r for r in data["workflow-steps"] if r["workflow_id"] == workflow["id"]),
            key=lambda row: row["step_order"],
        )
        workflows.append(workflow | {"steps": steps})
    policy_keys = {
        "security": "security_policies",
        "classification": "classifications",
        "privacy": "privacy_policies",
        "retention": "retention_policies",
        "residency": "residency_policies",
        "compliance": "compliance_requirements",
        "infrastructure": "infrastructure_policies",
    }
    return DigitalEnvironmentProfile(
        tenant=company,
        organization={
            "units": data["organizations"],
            "branches": data["branches"],
            "departments": data["departments"],
            "department_members": data["department-members"],
        },
        employees={
            "total": len(data["employees"]),
            "records": data["employees"],
            "identity_providers": data["identity-providers"],
            "identities": data["identity-accounts"],
            "groups": data["groups"],
            "group_memberships": data["group-memberships"],
            "roles": data["enterprise-roles"],
            "role_assignments": data["enterprise-role-assignments"],
        },
        applications=applications,
        permissions=data["resource-permissions"],
        data_sources=data["data-sources"],
        workflows=workflows,
        governance={
            key: [row for row in data["governance-policies"] if row["policy_type"] == kind]
            for kind, key in policy_keys.items()
        },
        discovery={
            "version": number,
            "generated_at": report["generated_at"],
            "discovery_run_id": str(run_id),
            "report": report,
        },
    ).model_dump(mode="json")


def generate_profile(work):
    tenant = lock_workspace(work)
    run = start_run(work)
    try:
        with work.session.begin_nested():
            tenant, inventory = collect_inventory(work)
            report = analyze_inventory(tenant, inventory)
            number = tenant.next_dep_version
            snapshot = build_document(tenant, inventory, number, report, run.id)
            version = DepVersion(
                tenant_id=work.tenant_id,
                discovery_run_id=run.id,
                version_number=number,
                profile_snapshot=snapshot,
                created_at=datetime.fromisoformat(report["generated_at"]),
            )
            work.session.add(version)
            work.session.flush()
            rows = []
            for kind, entity in [("company", tenant)] + [
                (kind, row) for kind, items in inventory.items() for row in items
            ]:
                for key in fact_keys(entity):
                    meta = entity.fact_metadata.get(key, {})
                    observed = meta.get("last_observed_at")
                    rows.append(
                        {
                            "tenant_id": work.tenant_id,
                            "dep_version_id": version.id,
                            "entity_type": kind,
                            "entity_id": entity.id,
                            "field_name": key,
                            "value": jsonable_encoder(getattr(entity, key)),
                            "source_provenance": meta.get("source_provenance", "unknown"),
                            "verification_state": meta.get("verification_state", "unknown"),
                            "owner_employee_id": UUID(meta["owner_id"])
                            if meta.get("owner_id")
                            else None,
                            "last_observed_at": datetime.fromisoformat(observed)
                            if observed
                            else None,
                            "approval_status": meta.get("approval_status", "pending"),
                            "confidence": meta.get("confidence"),
                            "evidence_note": meta.get("evidence_note", ""),
                        }
                    )
            if rows:
                work.session.execute(insert(DepFact), rows)
            tenant.next_dep_version += 1
            record(
                work.session,
                work.user.id,
                work.tenant_id,
                "dep.generated",
                "dep-versions",
                version.id,
                {"version": number},
            )
            work.session.flush()
    except Exception as error:
        logging.getLogger("axion").error("dep.generation.failed: %s", type(error).__name__)
        finish_run(work, run)
        return None, run
    finish_run(work, run, report)
    return version, run
