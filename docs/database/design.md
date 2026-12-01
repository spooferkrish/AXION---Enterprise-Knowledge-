# Phase 0 database contract

PostgreSQL is the canonical store. UUID identifiers and UTC timestamptz are used throughout. Keycloak owns credentials; users contain an immutable OIDC subject, never a password. A user may belong to several tenants and is not automatically an enterprise employee.

```mermaid
erDiagram
  users ||--o{ tenant_memberships : joins
  tenants ||--o{ tenant_memberships : authorizes
  tenants ||--o{ organizations : contains
  organizations ||--o{ branches : locates
  organizations ||--o{ departments : organizes
  departments ||--o{ department_members : assigns
  employees ||--o{ department_members : belongs
  employees ||--o{ identity_accounts : uses
  identity_providers ||--o{ identity_accounts : identifies
  groups ||--o{ group_memberships : includes
  employees ||--o{ group_memberships : joins
  enterprise_roles ||--o{ enterprise_role_assignments : grants
  applications ||--o{ application_owners : owns
  applications ||--o{ integrations : requests
  applications ||--o{ data_sources : exposes
  workflows ||--o{ workflow_steps : orders
  discovery_runs ||--o{ dep_versions : informs
  dep_versions ||--o{ dep_facts : preserves
```

Every enterprise table, including join tables and DEP facts, has tenant_id. Relationships use composite (tenant_id, id) foreign keys. Scope uniqueness by tenant. Enforce cycle checks for organization/department/manager trees and exclusive permission subjects/resources. Users are global; tenant records are their own tenant boundary.

Runtime uses a non-owner PostgreSQL role, without BYPASSRLS. Enable and force RLS on enterprise tables. Set authenticated user and tenant context using transaction-local settings. Membership is checked on each request, including after token issuance. Migrations use a separate owner. Deny absent context. Test with actual runtime credentials, never SQLite.

Discovery entities preserve per-field fact_metadata (provenance, verification, owner, observed time, approval, confidence). Snapshot fact rows copy this metadata. Unknown confidence is null, not a fabricated probability. Approval and verification are separate. Material edits invalidate approval. Use row revision checks to prevent silent concurrent overwrites. Archive referenced entities; do not cascade-delete enterprise history.

Canonical tables: tenants, users, tenant_memberships; organizations, branches, departments, department_members; employees, identity_providers, identity_accounts, groups, group_memberships, enterprise_roles, enterprise_role_assignments; applications, application_owners, integrations, data_sources; resource_permissions, workflows, workflow_steps, governance_policies; discovery_runs, dep_versions, dep_facts, audit_events.

DEP generation takes one consistent snapshot under a per-tenant lock. Enforce unique (tenant_id, version_number). Snapshots and audit rows cannot be rewritten or deleted by runtime. Approval decisions are appended to audit history. CSV import validates all rows before one atomic create-only transaction.
