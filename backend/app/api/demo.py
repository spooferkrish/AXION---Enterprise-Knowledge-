from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.permissions import Workspace
from app.core.security import current_user
from app.database.session import get_session
from app.modules.discovery import create_record, resources
from app.modules.tenants.models import User
from app.modules.tenants.schemas import CompanyInput
from app.modules.tenants.service import create_company

router = APIRouter(prefix="/api", tags=["demo"])


@router.post("/demo-workspaces", status_code=201)
def create_demo(
    user: Annotated[User, Depends(current_user)], session: Annotated[Session, Depends(get_session)]
):
    tenant = create_company(
        session,
        user,
        CompanyInput(
            name="[DEMO] Northstar Software",
            industry="B2B SaaS",
            company_size="100-500",
            headquarters="Colombo, Sri Lanka (demo)",
            business_model="Software subscriptions",
            business_needs="Map system ownership and access before connecting enterprise knowledge.",
            identifier="NORTHSTAR-DEMO",
        ),
    )
    tenant.fact_metadata = {
        key: dict(value, source_provenance="demo_seed")
        for key, value in tenant.fact_metadata.items()
    }
    work = Workspace(session, user, tenant.id, "admin")

    def add(kind, **values):
        spec = resources[kind]
        return create_record(work, spec, spec.schema.model_validate(values), source="demo_seed")

    organization = add("organizations", name="Northstar Software", identifier="NS")
    branches = [
        add("branches", name=name, organization_id=organization.id, location=place)
        for name, place in (
            ("Headquarters", "Colombo (demo)"),
            ("Delivery office", "Jaffna (demo)"),
        )
    ]
    departments = [
        add("departments", name=name, organization_id=organization.id)
        for name in ("Engineering", "Customer success", "Finance", "People operations")
    ]
    first = [
        "Maya",
        "Ravi",
        "Anika",
        "Fazil",
        "Nethmi",
        "Rohan",
        "Sara",
        "Amir",
        "Ishani",
        "Danushka",
    ]
    last = [
        "Fernando",
        "Perera",
        "Silva",
        "Raman",
        "Raj",
        "Dias",
        "Wijesinghe",
        "Hassan",
        "Jayasekara",
        "Senanayake",
    ]
    employees = []
    for index in range(100):
        name = first[index % 10] + " " + last[index // 10]
        manager = (
            None if index == 0 else employees[0].id if index <= 4 else employees[index % 4 + 1].id
        )
        person = add(
            "employees",
            name=name,
            employee_code=f"NS{index + 1:03}",
            work_email=f"employee{index + 1}@northstar.example.test",
            job_title="Founder"
            if index == 0
            else "Department lead"
            if index <= 4
            else "Specialist",
            employment_status="active" if index < 90 else "inactive",
            branch_id=branches[index % 2].id,
            manager_id=manager,
        )
        employees.append(person)
        department = departments[index - 1 if 1 <= index <= 4 else index % 4]
        add("department-members", employee_id=person.id, department_id=department.id)
    for index, department in enumerate(departments):
        department.owner_employee_id = employees[index + 1].id
    provider = add(
        "identity-providers",
        name="Northstar directory",
        provider_type="other",
        description="Synthetic directory inventory; no external connection.",
    )
    group = add("groups", name="All staff", provider_id=provider.id)
    for index, person in enumerate(employees):
        add(
            "identity-accounts",
            name=person.work_email,
            employee_id=person.id,
            provider_id=provider.id,
            external_subject=f"demo-subject-{index + 1}",
        )
        add("group-memberships", employee_id=person.id, group_id=group.id)
    role = add(
        "enterprise-roles",
        name="Knowledge reader",
        description="Recorded enterprise role, not an AXION workspace role.",
        provider_id=provider.id,
    )
    add("enterprise-role-assignments", role_id=role.id, group_id=group.id)
    applications = [
        add(
            "applications",
            name=name,
            vendor="Demo Systems",
            category=category,
            api_available=True,
            deployment_type="saas",
            hosting_description="Synthetic SaaS inventory",
        )
        for name, category in (
            ("Customer Platform", "CRM"),
            ("Team Workspace", "Collaboration"),
            ("Code Repository", "Engineering"),
        )
    ]
    for application in applications:
        add(
            "application-owners",
            application_id=application.id,
            employee_id=employees[0].id,
            owner_type="business",
        )
        add(
            "application-owners",
            application_id=application.id,
            employee_id=employees[1].id,
            owner_type="technical",
        )
        add(
            "resource-permissions",
            name=application.name + " read",
            role_id=role.id,
            application_id=application.id,
            access_level="read",
        )
    sources = []
    for index, (name, source_type, classification) in enumerate(
        (
            ("Customer records", "database", "restricted"),
            ("Company handbook", "document", "internal"),
            ("Engineering repository", "repository", "confidential"),
            ("Legacy archive", "document", "unknown"),
        )
    ):
        source = add(
            "data-sources",
            name=name,
            source_type=source_type,
            application_id=applications[index % 3].id,
            owner_employee_id=employees[index + 1].id,
            location_description="Synthetic source inventory; no content ingested.",
            classification=classification,
            contains_personal_data="yes" if index == 0 else "no",
            retention_days=365,
            data_residency="Documented demo region",
            deletion_policy="Owner-approved deletion under the demo policy.",
        )
        sources.append(source)
        add(
            "resource-permissions",
            name=name + " read",
            group_id=group.id,
            data_source_id=source.id,
            access_model="group_based",
            access_level="read",
        )
    add(
        "integrations",
        name="Future directory discovery",
        application_id=applications[1].id,
        connector_type="directory",
    )
    workflow = add(
        "workflows",
        name="Customer onboarding",
        department_id=departments[1].id,
        owner_employee_id=employees[2].id,
        description="Synthetic customer onboarding process.",
    )
    for index, name in enumerate(("Receive request", "Review access", "Approve handoff")):
        add(
            "workflow-steps",
            name=name,
            workflow_id=workflow.id,
            step_order=index + 1,
            responsible_employee_id=employees[index + 1].id,
            approval_type="owner" if index == 2 else "none",
            approver_employee_id=employees[0].id if index == 2 else None,
            application_id=applications[0].id,
            handoff_notes="Record the handoff decision and notify the responsible team (demo).",
        )
    for kind in (
        "security",
        "classification",
        "privacy",
        "retention",
        "residency",
        "compliance",
        "infrastructure",
    ):
        add(
            "governance-policies",
            name="Demo " + kind + " policy",
            policy_type=kind,
            policy_text="Synthetic policy for demonstration; administrator review required.",
            owner_employee_id=employees[0].id,
            classification="internal",
            retention_days=365 if kind == "retention" else None,
            data_residency="Documented demo region" if kind == "residency" else "",
            compliance_frameworks="Internal demo policy" if kind == "compliance" else "",
        )
    session.flush()
    return {"id": tenant.id, "name": tenant.name, "role": "admin"}
