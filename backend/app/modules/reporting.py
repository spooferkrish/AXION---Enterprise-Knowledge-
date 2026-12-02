from collections import Counter
from datetime import datetime, timezone

from sqlalchemy import select

from app.modules.discovery import resources
from app.modules.tenants.models import Tenant
from app.modules.verification import fact_keys, verification_state


def collect_inventory(work):
    tenant = work.session.get(Tenant, work.tenant_id)
    inventory = {
        path: list(
            work.session.scalars(
                select(spec.model)
                .where(spec.model.tenant_id == work.tenant_id, spec.model.archived.is_(False))
                .order_by(spec.model.created_at, spec.model.id)
            )
        )
        for path, spec in resources.items()
    }
    return tenant, inventory


def analyze_inventory(tenant, inventory):
    checks = []
    risks = []
    records = [("company", tenant)] + [
        (kind, row) for kind, rows in inventory.items() for row in rows
    ]

    def check(kind, row_id, label, passed, field=None):
        checks.append(
            {
                "kind": kind,
                "row_id": str(row_id) if row_id else None,
                "field": field,
                "label": label,
                "passed": bool(passed),
            }
        )

    for field in (
        "industry",
        "company_size",
        "headquarters",
        "business_model",
        "business_needs",
        "identifier",
    ):
        check(
            "company",
            tenant.id,
            "Company " + field.replace("_", " "),
            getattr(tenant, field),
            field,
        )
    required = (
        "organizations",
        "branches",
        "departments",
        "employees",
        "identity-providers",
        "identity-accounts",
        "groups",
        "enterprise-roles",
        "applications",
        "resource-permissions",
        "data-sources",
        "workflows",
        "governance-policies",
    )
    for kind in required:
        check(kind, None, resources[kind].label + " recorded", inventory[kind])
    assignments = {row.employee_id for row in inventory["department-members"]}
    app_owners = {}
    for row in inventory["application-owners"]:
        app_owners.setdefault(row.application_id, set()).add(row.owner_type)
    workflow_steps = {}
    for row in inventory["workflow-steps"]:
        workflow_steps.setdefault(row.workflow_id, []).append(row)
        if row.approval_type != "none":
            check(
                "workflow-steps",
                row.id,
                row.name + ": approval owner",
                row.approver_employee_id,
                "approver_employee_id",
            )
    for kind, row in records:
        name = getattr(row, "name", resources[kind].label if kind != "company" else tenant.name)
        state = verification_state(row)
        if state == "stale":
            risks.append(
                {
                    "kind": kind,
                    "row_id": str(row.id),
                    "severity": "review",
                    "message": name + ": stale evidence needs review",
                }
            )
        if kind == "employees":
            check(kind, row.id, name + ": department assignment", row.id in assignments)
            check(kind, row.id, name + ": job title", row.job_title, "job_title")
        if kind in ("departments", "data-sources", "workflows", "governance-policies"):
            check(
                kind,
                row.id,
                name + ": responsible owner",
                getattr(row, "owner_employee_id", None),
                "owner_employee_id",
            )
        if kind == "applications":
            for owner_type in ("business", "technical"):
                check(
                    kind,
                    row.id,
                    name + ": " + owner_type + " owner",
                    owner_type in app_owners.get(row.id, set()),
                )
        if kind == "data-sources":
            check(
                kind,
                row.id,
                name + ": classification",
                row.classification != "unknown",
                "classification",
            )
            check(
                kind,
                row.id,
                name + ": personal data assessment",
                row.contains_personal_data != "unknown",
                "contains_personal_data",
            )
            check(
                kind, row.id, name + ": retention", row.retention_days is not None, "retention_days"
            )
            check(kind, row.id, name + ": residency", row.data_residency, "data_residency")
            check(kind, row.id, name + ": deletion policy", row.deletion_policy, "deletion_policy")
            if row.classification == "unknown":
                risks.append(
                    {
                        "kind": kind,
                        "row_id": str(row.id),
                        "severity": "review",
                        "message": name + ": data classification is unknown",
                    }
                )
        if kind == "resource-permissions" and row.active:
            if state != "confirmed":
                risks.append(
                    {
                        "kind": kind,
                        "row_id": str(row.id),
                        "severity": "review",
                        "message": name + ": access rule is not verified",
                    }
                )
            if row.access_model == "abac":
                check(kind, row.id, name + ": ABAC conditions", row.conditions, "conditions")
        if kind == "workflows":
            check(kind, row.id, name + ": process steps", workflow_steps.get(row.id))
        if kind == "governance-policies":
            if row.policy_type == "retention":
                check(
                    kind,
                    row.id,
                    name + ": retention period",
                    row.retention_days is not None,
                    "retention_days",
                )
            if row.policy_type == "residency":
                check(
                    kind,
                    row.id,
                    name + ": residency requirement",
                    row.data_residency,
                    "data_residency",
                )
            if row.policy_type == "compliance":
                check(
                    kind,
                    row.id,
                    name + ": compliance requirements",
                    row.compliance_frameworks,
                    "compliance_frameworks",
                )
    states = Counter(verification_state(row) for _, row in records)
    fact_states = Counter(
        row.fact_metadata.get(key, {}).get("verification_state", "unknown")
        for _, row in records
        for key in fact_keys(row)
    )
    completed = sum(check["passed"] for check in checks)
    gaps = [check for check in checks if not check["passed"]]
    pending = sum(row.approval_status == "pending" for _, row in records)
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "completeness": {
            "completed": completed,
            "total": len(checks),
            "percentage": round(100 * completed / len(checks), 1) if checks else 0,
        },
        "counts": {kind: len(rows) for kind, rows in inventory.items()},
        "employee_status": dict(Counter(row.employment_status for row in inventory["employees"])),
        "approval_counts": {
            kind: dict(Counter(row.approval_status for row in rows))
            for kind, rows in inventory.items()
        },
        "classification_counts": dict(
            Counter(row.classification for row in inventory["data-sources"])
        ),
        "access_verification": dict(
            Counter(
                verification_state(row) for row in inventory["resource-permissions"] if row.active
            )
        ),
        "policy_counts": dict(Counter(row.policy_type for row in inventory["governance-policies"])),
        "verification": {
            state: states[state] for state in ("confirmed", "inferred", "unknown", "stale")
        },
        "fact_verification": {
            state: fact_states[state] for state in ("confirmed", "inferred", "unknown", "stale")
        },
        "pending_approvals": pending,
        "gaps": gaps,
        "risks": risks,
        "summary": str(len(gaps))
        + (
            " required discovery check needs attention."
            if len(gaps) == 1
            else " required discovery checks need attention."
        )
        if gaps
        else "Required discovery checks are recorded. Review verification and approval states before relying on the profile.",
    }
