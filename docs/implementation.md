# Phase 0 delivery ledger

Branch: `phase-0-Enterprise_Discovery`. Forty new commits after `bc3bd7f`; existing history is preserved. Each completed milestone must include its relevant proof. No completion is inferred from file existence.

| Commit | Milestone |
| --- | --- |
| 01/40 | Database design, architecture and delivery contract |
| 02/40 | Next.js and modular FastAPI scaffold |
| 03/40 | Local Docker Compose stack |
| 04/40 | Core persistence and migrations |
| 05/40 | PostgreSQL tenant isolation |
| 06/40 | Keycloak authentication |
| 07/40 | Company workspaces and switching |
| 08/40 | Roles and membership management |
| 09/40 | Append-only audit history |
| 10/40 | Organization discovery foundation (`799f5c1`, IDE commit) |
| 11/40 | Branded landing and workspace shell (`daf4828`, IDE commit) |
| 12/40 | Company, business units, branches, inventory forms and continuous integration |
| 13/40 | Organization hierarchy |
| 14/40 | Departments |
| 15/40 | Employees and department membership |
| 16/40 | Reporting relationships |
| 17/40 | Identity providers and accounts |
| 18/40 | Enterprise groups |
| 19/40 | Enterprise roles |
| 20/40 | Employee CSV import |
| 21/40 | Application models (`ebe2019`, IDE commit) |
| 22/40 | Application inventory and business/technical owners |
| 23/40 | Integration requests and revocable consent |
| 24/40 | Resource permission inventory |
| 25/40 | Access matrix |
| 26/40 | Data source persistence and relationships (`305a252`, IDE commit) |
| 27/40 | Sensitivity, residency, retention and privacy |
| 28/40 | Workflow builder and map |
| 29/40 | Governance policies |
| 30/40 | Review and approvals |
| 31/40 | Evidence and verification |
| 32/40 | Completeness and gaps |
| 33/40 | Durable discovery runs and reports |
| 34/40 | Computed overview dashboard and isolated 100-person demo |
| 35/40 | Immutable DEP generation and database guards (`5db6a09`, IDE commit) |
| 36/40 | DEP history, profile review and container build compatibility |
| 37/40 | Selected-version JSON and PDF export |
| 38/40 | Real OIDC browser journey, isolation and concurrent generation tests |
| 39/40 | Membership/audit screens, accessibility, bounded input and observability |
| 40/40 | Acceptance, recovery and handoff |

The chronological count includes the five IDE commits above. Their original messages and history are preserved; numbered messages written before concurrent commits were detected are not the authoritative count. Verify the total with `git rev-list --count bc3bd7f..HEAD` at the Phase 0 handoff.

Proof is summarized in [acceptance](acceptance.md). The backend suite uses actual PostgreSQL runtime credentials and tests RLS, composite tenant references, append-only history, immutable snapshots, stale revisions, failure rollback, revoked access, and concurrent version allocation. Browser tests use real Keycloak registration and cover discovery forms, workflow visualization, CSV preview, approval, version preservation, workspace switching, responsive layouts, and logout. Linux validates native PDF output; [operations](operations.md) supplies executable backup and recovery verification.
