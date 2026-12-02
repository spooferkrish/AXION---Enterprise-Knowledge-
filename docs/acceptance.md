# Phase 0 acceptance — 3 December 2026

The delivered scope is the local, administrator-led Enterprise Discovery MVP. All ten discovery modules are implemented. The original roadmap remains the product contract; this document identifies the proof and practical limits.

| Acceptance criterion | Evidence |
| --- | --- |
| Registration and company workspaces | Real Keycloak browser registration, company creation, workspace switching, and logout |
| Organization and branches | Inventory CRUD, hierarchy cycle rejection, linked-record validation, and browser organization creation |
| Departments and reporting relationships | Tenant-scoped department tests and organization/employee hierarchy tests |
| Employees and identity accounts | Directory, department memberships, manager relationships, identity tests, and CSV preview/atomic-import tests |
| Applications and ownership | Application and business/technical owner tests and demo inventory |
| Roles, groups, and permissions | Enterprise group/role tests, exclusive permission-subject validation, and named access matrix |
| Sources and classifications | Source ownership, sensitivity, privacy, residency, retention, and tenant-link tests |
| Workflow visualization | Ordered workflow tests and actual ReactFlow nodes rendered in the browser journey |
| Governance policies | Seven supported policy areas, validated owner links, and governance tests |
| Gaps and verification | Computed completeness and rule-based risks; empty workspace scores zero; provenance and unknown/confidence tests |
| DEP generation and export | Immutable snapshot/fact tests, selected-version JSON, escaped/resource-isolated native Linux PDF, full 100-person PDF export |
| Version and audit review | Snapshot preservation after edits, reasoned approvals, append-only audit tests, history screens |
| Isolation and authorization | Real PostgreSQL runtime-role RLS, forced policies on all tenant tables, foreign-tenant rejection, database composite references, role checks, and immediate membership revocation |

## Executed checks

- Linux backend suite: **54 passed**, including a separate run against a freshly provisioned database and all migrations. A single upstream Starlette/httpx deprecation warning remains; tests pass.
- Focused export validation: **3 passed**, including the populated 100-person profile, escaped evidence notes, and blocked file/network resource loading. PDF layout was simplified after the populated export exposed substantial table-rendering cost.
- Real Edge browser suite: **2 passed** against built Docker services, with native PDF export required. Covers signed-in discovery forms, workflow map, CSV preview, profile approval, immutable versions, cross-origin mutation rejection, workspace switching, and logout.
- TypeScript checking and production builds passed. Backend Ruff lint and formatting checks passed.
- Fresh PostgreSQL initialization and migration succeeded in a separate `axion-phase0-acceptance` Compose project. Its temporary resources were removed; the working volume was preserved.
- Coordinated backup and restore check succeeded using temporary databases: **2 tenants, 100 employees, 2 profiles, 3,799 facts, and 455 audit events**, plus the Keycloak databases. Original databases were preserved.
- Populated dashboard screenshots were reviewed at **1440, 768, and 390 pixels**. Browser checks reject horizontal document overflow. Forms use native modal focus handling and labeled controls; reduced-motion styles are present.

## Completeness and evidence

Completeness measures whether defined discovery information has been recorded: company attributes, inventory dimensions, employee assignments/titles, application owners, source classification/privacy/retention/residency/deletion, workflow steps/approval owners, and policy-specific fields. The denominator includes applicable record-level checks. It is not a confidence score or a security certification.

Record and per-field verification states are shown separately as confirmed, inferred, unknown, or stale. Confidence is null unless explicitly supplied by a person. Approval records a decision and reason without converting unknown facts into confirmed ones. Demo records are labeled synthetic, carry `demo_seed` provenance, and do not imply live system access.

## Practical limits

- Local Docker delivery only. Keycloak development mode, HTTP, and local credentials require a separate production deployment design before internet exposure.
- Discovery is manual plus employee CSV import. Integration requests record consent without connecting or ingesting content. Email invitations and SMTP password-reset delivery are not configured.
- PDF generation is synchronous and takes tens of seconds for the full demo on this machine. JSON is the faster machine-readable export. Larger inventories and concurrent PDF demand need a background export job before expanding beyond the demonstrated workload.
- Rule-based risks reflect recorded information; they are not penetration testing or automatic policy enforcement in external systems.
- Public launch, load/soak testing, a full assistive-technology audit, live connectors, AI answers, document indexing, and the Phase 1 graph were outside this implementation.
- The landing page deliberately uses an honest product preview and restrained motion. The marketing-oriented design inspector flags its picture/motion quotas; those decorative requirements were not added to the discovery MVP. Responsive wrapping and the populated application layouts were checked directly.

Operational commands and the tested recovery process are in [operations](operations.md). The chronological commit count, including preserved IDE commits, is in [the delivery ledger](implementation.md).
