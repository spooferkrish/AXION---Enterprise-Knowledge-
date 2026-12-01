# AXION Phase 0 – Complete Development Roadmap

**Enterprise Digital Discovery: from zero to a working MVP**

Based on the *AXION Consolidated Enterprise Blueprint*, Phase 0 should be built as a standalone, working enterprise discovery product **before** starting Phase 1 (Digital Environment Graph).

**Goal:** a system where a company administrator can register their company, map its organizational structure, discover departments, employees, applications, permissions, data sources, workflows and security policies, and finally generate a structured **Digital Environment Profile (DEP)**.

---

## Referenced Assets (attach separately)

The original instructions reference images that are not included in this file. Attach them alongside this file when working in Codex:

| Reference | Used in |
|---|---|
| UI colour palette image | Section 1.4 – UI/UX roadmap |
| `7.Proposed processing pipeline.jpg` | Section 1.7 – DEP generation |
| `8.1Database architecture.png` | Part 2, Section 1 – Database architecture |
| `9.1 PostgreSQL ER diagram.png` | Part 2, Section 3 – ER diagram |

---

## Table of Contents

**Part 1 – Roadmap**

1. [What exactly are we building?](#11-what-exactly-are-we-building)
2. [Phase 0 – Scope and modules](#12-phase-0--scope-and-modules)
3. [Technical roadmap – development order](#13-technical-roadmap--development-order)
4. [UI/UX roadmap – screens](#14-uiux-roadmap--what-screens-should-we-build)
5. [Recommended technology stack](#15-recommended-technology-stack--zero-cost-first)
6. [Automated vs. manual](#16-what-should-be-automated-and-what-should-be-manual)
7. [DEP generation](#17-dep-generation--the-most-important-phase-0-feature)
8. [Security requirements](#18-security-requirements--implement-from-the-beginning)
9. [What NOT to build in Phase 0](#19-what-not-to-build-during-phase-0)
10. [Phase 0 completion criteria](#110-phase-0-completion-criteria)
11. [Development strategy](#111-recommended-development-strategy)

**Part 2 – Step 1: Technical Foundation & Database Design**

1. [Database architecture](#21-database-architecture)
2. [Complete Phase 0 database entities](#22-complete-phase-0-database-entities)
3. [PostgreSQL ER diagram](#23-postgresql-er-diagram)
4. [Important database design decisions](#24-important-database-design-decisions)
5. [Project repository structure](#25-project-repository-structure)

---

# Part 1 – Roadmap

## 1.1 What exactly are we building?

AXION Phase 0 is an **intelligent digital audit system for companies**.

**Example:** a company called *ABC Technologies* signs up for AXION. AXION should help its administrator answer:

- What does our company look like?
- What departments do we have?
- Who works in each department?
- Which applications do we use?
- Where is our company data stored?
- Who owns each application?
- Who has access to which systems?
- What business workflows do we follow?
- What security and privacy policies do we have?
- What information is still missing?

At the end, AXION produces a **versioned Digital Environment Profile**.

> **Important architectural principle:** Phase 0 *discovers and records* the environment. It does **not** automatically obtain permission to read company data, ingest documents, or execute actions. Those require separate approvals in later phases.
>
> Central principle of the blueprint: **Discover first. Index later. Connect only what the company has authorized.**

---

## 1.2 Phase 0 – Scope and modules

Phase 0 is divided into **10 development modules**.

| No. | Module | What it does |
|---|---|---|
| 01 | Company onboarding | Register company and business information |
| 02 | Organization discovery | Map branches, business units and hierarchy |
| 03 | Department discovery | Create departments, teams and owners |
| 04 | Employee discovery | Record employee identities and organizational relationships |
| 05 | Application discovery | Inventory CRM, ERP, HRMS, email, storage, etc. |
| 06 | Identity & access discovery | Record identity providers, groups, roles and permissions |
| 07 | Data source discovery | Inventory databases, documents, emails and repositories |
| 08 | Workflow discovery | Map business processes, approvals and handoffs |
| 09 | Governance discovery | Record classification, privacy, retention and compliance policies |
| 10 | DEP generation | Validate information and generate the company profile |

These modules cover the ten discovery dimensions in the blueprint, including infrastructure and business needs.

---

## 1.3 Technical roadmap – development order

Do **not** develop all ten modules simultaneously. Build them in dependency order.

> These are proposed development stages, not durations specified in the original blueprint.

### Stage 1 – Foundation
- Set up frontend, backend and database.
- Create multi-tenant architecture.
- Implement company registration and login.
- Build administrator dashboard layout.

**Deliverable:** Working AXION workspace

### Stage 2 – Company and organization discovery
- Company profile.
- Business units and branches.
- Organizational hierarchy.
- Department creation and ownership.
- Department CRUD operations.

**Deliverable:** Organization inventory

### Stage 3 – Employee and identity discovery
- Employee directory.
- Employee-to-department mapping.
- Job titles and reporting managers.
- Identity provider information.
- Groups and role records.

**Deliverable:** Employee and identity inventory

### Stage 4 – Application discovery
- Application inventory.
- Application categories.
- Application ownership.
- Deployment types.
- API and integration capability records.
- Application lifecycle status.

**Deliverable:** Enterprise application inventory

### Stage 5 – Permission and data source discovery
- RBAC, group-based and ABAC permission records.
- Resource access matrix.
- Document and database source inventory.
- Source ownership and classification.
- Data sensitivity and retention metadata.

**Deliverable:** Access and data source inventory

### Stage 6 – Workflow and governance discovery
- Business process builder.
- Workflow approval steps.
- System dependencies.
- Security and compliance questionnaire.
- Privacy, retention and data residency policies.

**Deliverable:** Workflow and governance inventory

### Stage 7 – DEP generation and validation
- Completeness calculation.
- Missing information detection.
- Confirmed / inferred / unknown / stale status.
- Generate Digital Environment Profile.
- Version history and PDF/JSON export.

**Deliverable:** Digital Environment Profile

### Stage 8 – Testing and finalization
- Multi-tenant isolation testing.
- Permission testing.
- Input validation.
- Audit logs.
- Error handling.
- Mock enterprise demonstration.

**Deliverable:** Phase 0 MVP

---

### 1.3.1 Technical architecture

Use a **modular monolith** for the first version, rather than microservices.

This keeps deployment, debugging and maintenance inexpensive. Each discovery module can still have its own backend service/module boundaries.

### 1.3.2 Backend architecture

Use separate Python modules rather than one huge API file.

```text
backend/
│
├── app/
│   ├── main.py
│   ├── core/
│   │   ├── config.py
│   │   ├── security.py
│   │   └── permissions.py
│   │
│   ├── modules/
│   │   ├── tenants/
│   │   ├── organizations/
│   │   ├── departments/
│   │   ├── employees/
│   │   ├── identities/
│   │   ├── applications/
│   │   ├── permissions/
│   │   ├── data_sources/
│   │   ├── workflows/
│   │   ├── governance/
│   │   └── dep/
│   │
│   ├── database/
│   ├── audit/
│   └── api/
│
├── tests/
├── alembic/
├── requirements.txt
└── Dockerfile
```

Each module should contain:

- `models.py` – Database models.
- `schemas.py` – Request and response validation.
- `routes.py` – REST endpoints.
- `service.py` – Business logic.
- `repository.py` – Database operations.
- `tests/` – Unit and integration tests.

### 1.3.3 Database design

Use **PostgreSQL** as the main source of truth.

The following is the recommended initial Phase 0 database structure.

#### Core database tables

| Table | Purpose |
|---|---|
| `tenants` | Company workspaces |
| `users` | AXION platform users |
| `organizations` | Company and business units |
| `branches` | Office locations |
| `departments` | Departments and hierarchy |
| `department_members` | Employee assignments |
| `employees` | Employee directory |
| `identity_providers` | Entra, Google, etc. |
| `identity_accounts` | Accounts linked to employees |
| `groups` | Enterprise security groups |
| `group_memberships` | Group membership |
| `applications` | Enterprise software |
| `application_owners` | Application ownership |
| `integrations` | Integration requests and status |
| `data_sources` | Data repositories and sources |
| `resource_permissions` | Discovered access rules |
| `workflows` | Business processes |
| `workflow_steps` | Approvals and handoffs |
| `governance_policies` | Classification and retention |
| `audit_events` | Activity and approval records |
| `dep_versions` | Versioned profile snapshots |
| `discovery_runs` | Discovery execution records |

> This is a proposed implementation schema based on the blueprint's logical data model, not a verbatim SQL schema.

#### Important database rules

1. Every enterprise-owned record must have a `tenant_id`.
2. Use foreign keys to preserve relationships.
3. Use UUIDs for primary identifiers.
4. Store timestamps in UTC.
5. Store secrets outside ordinary database records.
6. Keep audit events append-only.
7. Implement PostgreSQL Row-Level Security (RLS) for tenant isolation.

#### DEP record metadata

For DEP records, also maintain:

```json
{
  "source_provenance": "admin_entry",
  "verification_state": "confirmed",
  "owner_id": "uuid",
  "last_observed_at": "timestamp",
  "approval_status": "pending",
  "confidence": 0.95
}
```

The verification state must support:

- `confirmed`
- `inferred`
- `unknown`
- `stale`

### 1.3.4 Backend API endpoints

Start with a REST API.

| Method | Endpoint | Function |
|---|---|---|
| POST | `/api/tenants` | Register company |
| GET | `/api/tenants/{id}/profile` | Get company profile |
| POST | `/api/tenants/{id}/departments` | Add department |
| GET | `/api/tenants/{id}/departments` | List departments |
| POST | `/api/tenants/{id}/employees` | Add employee |
| GET | `/api/tenants/{id}/identities` | List identities |
| POST | `/api/tenants/{id}/applications` | Register application |
| GET | `/api/tenants/{id}/applications` | List applications |
| POST | `/api/tenants/{id}/discovery-runs` | Start discovery |
| GET | `/api/discovery-runs/{id}` | Check progress |
| GET | `/api/tenants/{id}/governance` | View policies |
| GET | `/api/tenants/{id}/audit-events` | View audit history |

---

## 1.4 UI/UX roadmap – what screens should we build?

AXION should look like an **enterprise SaaS product**, not a traditional questionnaire application.

### UI requirements

- A **UI colour palette image** is provided with these instructions – follow it.
- The UI must be **modern, smooth and animated**.
- Navigation transitions must be **smooth and animated**.
- Overall look and feel must be **premium**.
- Include a **Home page** (landing page) for the product.
- After **sign up or sign in**, show an **"Import company data"** option in the header.
- When "Import company data" is clicked, show the details/flows below with proper navigation.

### 1.4.1 Main application navigation

```text
AXION
Enterprise Discovery
Phase 0

WORKSPACE
  - Overview
  - Company Profile
  - Organization Structure
  - Departments & Employees

DIGITAL ENVIRONMENT
  - Applications
  - Identity & Access
  - Data Sources
  - Workflows

GOVERNANCE
  - Security & Compliance
  - Approvals
  - Audit Logs

OUTPUTS
  - Discovery Report
  - Digital Environment Profile
```

### 1.4.2 Detailed screen-by-screen design

**Screen 01 – Company onboarding**
- Company name, industry and size.
- Headquarters and branches.
- Business model.
- Organization identifier.
- Administrator information.

**Screen 02 – Organization structure**
- Visual hierarchy builder.
- CEO / CTO / CFO / COO.
- Business units and branches.
- Parent-child relationships.
- Department ownership.

**Screen 03 – Employee directory**
- Employee list.
- Department and manager.
- Employment status.
- Work email.
- Linked identity accounts.

**Screen 04 – Application inventory**
- CRM, ERP, HRMS, email and storage.
- Vendor and deployment type.
- Application owner.
- API availability.
- Integration status.

**Screen 05 – Identity and permissions**
- Users and groups.
- Roles and access levels.
- Resource permission matrix.
- RBAC / ABAC.
- Unknown or unverified permissions.

**Screen 06 – Data source inventory**
- Databases, PDFs and documents.
- Email and messaging sources.
- Repositories.
- Data owner.
- Sensitivity and retention.

**Screen 07 – Workflow discovery**
- Process name.
- Responsible department.
- Approval stages.
- People and applications involved.
- Handoffs and dependencies.

**Screen 08 – Governance**
- Public / Internal / Confidential / Restricted.
- Data residency.
- Retention and deletion.
- Privacy rules.
- Compliance requirements.

**Screen 09 – Discovery report and DEP**
- Overall completeness.
- Missing information.
- Unverified records.
- Security risks.
- Approval status.
- Export DEP.

### 1.4.3 Dashboard widgets

The main dashboard should be populated with **demo data for now**.

| Widget | Display |
|---|---|
| Organization | Branches and departments |
| Employees | Total active / inactive |
| Applications | Discovered / approved / pending |
| Data sources | Registered sources |
| Access | Verified / unknown permissions |
| Governance | Policy completion |
| Discovery | Completeness percentage |
| Risk register | Open findings |

Use a clear visual distinction between **verified, pending, inferred, unknown and stale** records.

---

## 1.5 Recommended technology stack – zero-cost first

Do not spend money on enterprise software during the first development stage. Use open-source technologies that run locally on development machines, with optional free hosting for demonstrations.

### 1.5.1 Final recommended stack

| Area | Technology | Purpose | Cost |
|---|---|---|---|
| Frontend | Next.js + TypeScript | React-based dashboard and application frontend framework | Free / Open source |
| Frontend | Tailwind CSS + shadcn/ui | Professional enterprise UI components | Free |
| Frontend | TanStack Table + React Flow | Inventory tables and visual organization/workflow diagrams | Free |
| Backend | Python + FastAPI | REST APIs and discovery business logic | Free |
| Backend | Pydantic | Data validation and schemas | Free |
| Backend | SQLAlchemy + Alembic | ORM and database migrations | Free |
| Database | PostgreSQL | Canonical enterprise metadata database | Free |
| Database | pgAdmin | Database administration | Free |
| Auth & security | Keycloak | Self-hosted authentication and SSO | Free |
| Auth & security | OPA or Casbin | Policy and authorization evaluation | Free |
| Dev & deployment | Docker Compose | Local development environment | Free |
| Dev & deployment | GitHub | Source control and CI/CD | Free tier |
| Dev & deployment | OpenTelemetry | Application observability and traces | Free |

### 1.5.2 Additional tools – only when necessary

| Requirement | Tool | When to implement |
|---|---|---|
| Background jobs | Celery + Redis | When automated discovery is introduced |
| Relationship graph | Apache AGE | Phase 1 |
| Secrets management | OpenBao | When connectors need credentials |
| PDF generation | WeasyPrint | DEP export |
| Automated testing | Pytest + Playwright | Throughout |
| API documentation | FastAPI Swagger | Throughout |
| Charts | Recharts | Dashboard |
| Audit | Structured JSON logging | Throughout |

The blueprint separates relational, graph and vector storage responsibilities. Graph and vector components belong to later phases, **not** the initial Phase 0 MVP.

### 1.5.3 Free hosting options

**Option A – Completely local development** *(recommended initially)*

- Frontend: `localhost:3000`
- Backend: `localhost:8000`
- PostgreSQL: Docker container
- Keycloak: Docker container
- GitHub: source code backup

**Additional hosting cost during development: Rs. 0** – everything runs on your own computer.

**Option B – Public demonstration**

- Frontend: Vercel Hobby.
- Backend: Render free service, where available.
- Database: Supabase or Neon free tier.
- GitHub: free repository.

**Cost: Rs. 0\*** – *potentially zero within provider free limits. Availability, sleep behaviour, storage, compute and usage limits apply.*

**Useful official websites:** Next.js, FastAPI, PostgreSQL, Keycloak, shadcn/ui, React Flow, Docker, Vercel pricing, Render pricing, Neon pricing.

---

## 1.6 What should be automated and what should be manual?

This is a critical architectural decision.

**Do not** attempt to build automatic enterprise discovery for every application immediately. Start with **administrator-led discovery**, then introduce automation gradually.

| Discovery area | MVP implementation | Future enhancement |
|---|---|---|
| Company | Manual onboarding | Import organization metadata |
| Departments | Manual entry | Directory-based suggestions |
| Employees | CSV import / manual | Entra / Google directory |
| Applications | Manual inventory | SaaS discovery APIs |
| Permissions | Manual access matrix | IdP and application permission discovery |
| Data sources | Manual registration | Authorized connectors |
| Workflows | Visual / manual builder | Workflow system discovery |
| Governance | Administrator questionnaire | Policy evidence and validation |

**Example:** an administrator adds Microsoft Teams as an application. AXION records:

- Application name.
- Vendor.
- Category.
- Department using it.
- Business owner.
- Technical owner.
- Deployment type.
- Available API.
- Integration status.
- Approval status.

> AXION **must not** start reading Teams messages simply because the administrator registered the application. Only an explicitly authorized integration can proceed to Phase 2.
>
> This distinction is essential for the security model.

---

## 1.7 DEP generation – the most important Phase 0 feature

The Digital Environment Profile is the **final output of Phase 0**.

Implement a DEP generation engine that combines all discovery records into one versioned profile.

**Proposed processing pipeline:** see the attached image `7.Proposed processing pipeline.jpg`.

### Example DEP output

> Illustrative structure only, not an actual discovered company profile.

```json
{
  "tenant": {
    "name": "ABC Technologies",
    "industry": "Software",
    "size": "100-500"
  },
  "organization": {
    "departments": [],
    "branches": [],
    "hierarchy": []
  },
  "employees": {
    "total": 0,
    "identities": [],
    "groups": []
  },
  "applications": [],
  "permissions": [],
  "data_sources": [],
  "workflows": [],
  "governance": {
    "classifications": [],
    "retention_policies": [],
    "privacy_policies": []
  },
  "discovery": {
    "version": 1,
    "status": "draft",
    "verification": "pending"
  }
}
```

### The DEP should contain

1. Company overview.
2. Organization hierarchy.
3. Department directory.
4. Employee and identity inventory.
5. Application inventory.
6. Access and permission matrix.
7. Data source inventory.
8. Business workflow maps.
9. Governance and security policies.
10. Missing information and risk register.

It should also preserve **provenance, verification state, ownership, last-observed time and approval status** for individual facts.

---

## 1.8 Security requirements – implement from the beginning

AXION is an enterprise product. Security cannot be something added at the end. These are the minimum requirements for Phase 0.

| Security feature | Implementation |
|---|---|
| Multi-tenancy | Every company has an isolated tenant |
| Authentication | Keycloak / secure session |
| Authorization | RBAC |
| Database isolation | PostgreSQL RLS |
| Password security | Argon2id via supported authentication implementation |
| API protection | JWT validation and permission checks |
| Audit logs | Actor, action, resource, timestamp |
| Sensitive information | Avoid storing unnecessary personal information |
| Connector credentials | Encrypted secrets outside normal records |
| Approval system | Explicit administrator/owner approval |

### Important security scenarios to test

- Company A must **never** access Company B's records.
- A normal employee must not access administrator functions.
- An employee must not automatically inherit permissions from a job title.
- An application marked as *discovered* must not become automatically *connected*.
- An unverified permission must not be represented as confirmed.
- Deleting or revoking access must be reflected in the appropriate records.

The blueprint's production checklist specifically requires: tenant isolation, explicit and revocable connector authorization, visible discovery failures, permission preservation and auditability.

---

## 1.9 What NOT to build during Phase 0

This is how to avoid wasting development time.

| Feature | Development phase |
|---|---|
| Digital Environment Graph | Phase 1 |
| Automatic enterprise connectors | Phase 2 |
| Document extraction and NLP | Phase 3 |
| Embeddings and vector search | Phase 4 |
| RAG | Phase 4 |
| LLM question answering | Phase 5 |
| Multi-agent system | Phase 6 |
| Advanced orchestration | Phase 7 |

The database may be designed so these features can be added later, but **do not implement them now**.

---

## 1.10 Phase 0 completion criteria

Phase 0 is complete when the following scenario can be demonstrated from beginning to end.

### AXION MVP acceptance checklist

**Implementation progress: 0 / 13**

- [ ] Administrator can register and create a company workspace
- [ ] Company structure and branches can be recorded
- [ ] Departments and reporting relationships can be mapped
- [ ] Employees and identity accounts can be registered
- [ ] Applications and their owners can be inventoried
- [ ] Roles, groups and resource permissions can be recorded
- [ ] Data sources and their classifications can be registered
- [ ] Business workflows can be created and visualized
- [ ] Governance and compliance policies can be recorded
- [ ] Discovery gaps and verification status can be displayed
- [ ] DEP can be generated and exported
- [ ] DEP versions and audit history can be reviewed
- [ ] Tenant isolation and authorization tests pass

The final demonstration should use a **mock mid-sized B2B SaaS company**, as suggested in the blueprint, with sample identity, knowledge and structured-business-data silos. Test different user personas against the access matrix before considering Phase 0 ready for production.

---

## 1.11 Recommended development strategy

Follow this sequence rather than immediately coding all the modules.

### Development milestones

| Milestone | Name | Scope |
|---|---|---|
| 1 | Foundation | Next.js + FastAPI + PostgreSQL + Docker + authentication |
| 2 | Discovery engine | Company, organization, departments, employees and identities |
| 3 | Enterprise inventory | Applications, permissions, data sources and workflows |
| 4 | Governance engine | Classification, approval, audit and validation |
| 5 | DEP engine | Completeness, verification, versioning and export |
| 6 | Security and testing | Multi-tenant tests, permission validation and final demonstration |

### Final technology decision

Lock in this stack for the initial AXION Phase 0 build:

| Area | Choice |
|---|---|
| Frontend | Next.js + TypeScript |
| UI | Tailwind + shadcn/ui |
| Backend | Python + FastAPI |
| Database | PostgreSQL |
| Authentication | Keycloak |
| Authorization | Casbin + PostgreSQL RLS |
| Diagrams | React Flow |
| Deployment | Docker Compose (local); optional free hosting for demos |

> **Key recommendation:** Build a **complete manual discovery flow first**. Once it works, add CSV import, then Google Workspace / Microsoft Entra discovery, and finally other enterprise connectors. This gives a working product without paying for external APIs or depending on enterprise accounts during initial development.

---

# Part 2 – Step 1: Technical Foundation & Database Design

Build AXION in the correct order. Before writing frontend pages or backend APIs, establish the **database architecture**.

**First deliverable:** the Phase 0 Database Design (ERD).

This will become the foundation for:

- Backend development using FastAPI.
- PostgreSQL database implementation.
- Frontend integration using Next.js.
- Multi-company (multi-tenant) architecture.
- Digital Environment Profile generation.
- Future Phase 1 Digital Environment Graph.

---

## 2.1 Database architecture

See the attached image `8.1Database architecture.png`.

This is the logical architecture. The next step is to define the actual tables and their relationships.

---

## 2.2 Complete Phase 0 database entities

Divide the database into **six logical groups**.

| Group | Tables |
|---|---|
| Tenant management | `tenants`, `users`, `tenant_memberships` |
| Organization | `organizations`, `branches`, `departments`, `department_members` |
| Identity | `employees`, `identity_providers`, `identity_accounts`, `groups`, `group_memberships` |
| Enterprise inventory | `applications`, `application_owners`, `integrations`, `data_sources` |
| Business and governance | `resource_permissions`, `workflows`, `workflow_steps`, `governance_policies` |
| Discovery and audit | `discovery_runs`, `dep_versions`, `dep_facts`, `audit_events` |

---

## 2.3 PostgreSQL ER diagram

See the attached image `9.1 PostgreSQL ER diagram.png`.

> This is the **initial logical ERD**, not the final migration-ready schema. Before implementation, add:
>
> - constraints
> - indexes
> - composite tenant-aware foreign keys
> - approval metadata
> - the detailed access-control model
>
> The blueprint's canonical entities and relationships are the basis for this design.

---

## 2.4 Important database design decisions

Five decisions to lock before coding.

### 1. Separate AXION users from enterprise employees

An AXION administrator account is **not** automatically an employee record in the customer's company. One AXION user can also belong to multiple customer workspaces.

### 2. Every enterprise record belongs to a tenant

```text
Company A
  ├── Departments
  ├── Employees
  ├── Applications
  └── Permissions

Company B
  ├── Departments
  ├── Employees
  ├── Applications
  └── Permissions
```

**No cross-tenant data access.**

### 3. Preserve source provenance

Every discovered fact should identify whether it came from:

- Administrator input.
- CSV import.
- Authorized API.
- Interview.
- Infrastructure export.

### 4. Separate discovery from approval

An application being registered does **not** mean its connector is authorized.

### 5. Keep the DEP versioned

```text
DEP Version 1 → Initial discovery
DEP Version 2 → Updated employees
DEP Version 3 → New applications
DEP Version 4 → Updated permissions
```

**Never silently overwrite the historical approved profile.**

These decisions preserve the DEP's role as a versioned and evidence-backed enterprise record.

---

## 2.5 Project repository structure

Create one repository: **`axion-enterprise-discovery`**

Recommended structure:

```text
axion-enterprise-discovery/
│
├── frontend/
│   ├── app/
│   │   ├── (auth)/
│   │   ├── dashboard/
│   │   ├── company/
│   │   ├── organization/
│   │   ├── employees/
│   │   ├── applications/
│   │   ├── permissions/
│   │   ├── data-sources/
│   │   ├── workflows/
│   │   ├── governance/
│   │   └── dep/
│   ├── components/
│   ├── hooks/
│   ├── lib/
│   └── types/
│
├── backend/
│   ├── app/
│   │   ├── core/
│   │   ├── modules/
│   │   ├── database/
│   │   ├── middleware/
│   │   ├── audit/
│   │   └── main.py
│   ├── alembic/
│   ├── tests/
│   └── requirements.txt
│
├── docs/
│   ├── architecture/
│   ├── database/
│   ├── api/
│   └── security/
│
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```
