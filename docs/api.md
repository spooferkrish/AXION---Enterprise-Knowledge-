# Phase 0 API contract

FastAPI exposes `/api`; interactive schemas are at `http://localhost:8000/docs`. Direct clients supply an OIDC bearer access token issued by the AXION realm for audience `axion-api`. Browsers use the same-origin Next.js `/api` proxy with an encrypted HttpOnly session cookie. Browser mutations require an exact matching Origin.

`GET /api/me` returns the current AXION account ID and email. `GET/POST /api/tenants` lists memberships or creates a company. Tenant operations use `/api/tenants/{tenant_id}`. A fresh membership lookup and Casbin permission check precede each operation. Foreign workspaces and hidden profiles return 404; insufficient roles return 403.

| Relative route | Behavior |
| --- | --- |
| `/profile` | GET/PUT company details |
| `/inventory-schema` | Bounded inventory forms and relationship definitions |
| `/{resource}` | GET bounded list; POST validated record |
| `/{resource}/{id}` | GET/PUT record; DELETE archives with revision |
| `/hierarchy/{resource}` | Organization, department, or employee reporting tree |
| `/memberships` | Administrator GET/PUT membership management |
| `/audit-events` | Administrator append-only audit history |
| `/imports/employees/preview` | Multipart CSV validation and first 20 valid rows |
| `/imports/employees` | Atomic create-only employee import |
| `/approvals` | Administrator review inbox |
| `/approvals/{kind}/{id}` | POST reasoned, revision-checked decision |
| `/evidence/{kind}/{id}` | GET/POST per-field verification and evidence |
| `/access-matrix` | Recorded access rules with subject/resource names and verification |
| `/discovery-report` | Computed counts, rule-based checks, gaps, and risks |
| `/discovery-runs` | POST validation run; GET tenant run history |
| `/dep-versions` | POST immutable snapshot; GET paginated history |
| `/dep-versions/{id}` | Selected snapshot and mutable review metadata |
| `/dep-versions/{id}/approval` | Administrator POST profile decision |
| `/dep-versions/{id}/export?format=json` | Selected version JSON attachment |
| `/dep-versions/{id}/export?format=pdf` | Selected version PDF attachment |

Inventory resource names and full input schemas come from `/inventory-schema`. Workflow maps and integration consent have dedicated endpoints documented in OpenAPI. Run progress also supports `/api/discovery-runs/{run_id}`. `POST /api/demo-workspaces` creates a new isolated demo company.

Lists return `items` and `total`, with bounded `limit` and `offset`. Inventory lists additionally return `reference_labels` for links in the selected page, restricted to the current tenant. Mutations validate all linked entities within that tenant. Updates and review decisions carry `revision`; stale edits return 409. Archives require `?revision=N` and reject active dependencies. Historical records and snapshots are retained.

The employee import accepts UTF-8 CSV up to 5 MB and 10,000 rows, with `name,employee_code,work_email` required. Preview and commit both validate the whole file. Duplicate identifiers, unsupported columns, invalid links, or malformed rows prevent the entire import. No upsert or overwrite occurs.

## DEP JSON

JSON export is the selected version envelope, including `version_number`, approval metadata, and `profile_snapshot`. The snapshot has `schema_version: 1` and these sections:

```json
{
  "schema_version": 1,
  "tenant": {},
  "organization": {},
  "employees": {},
  "applications": [],
  "permissions": [],
  "data_sources": [],
  "workflows": [],
  "governance": {},
  "discovery": {}
}
```

The objects contain actual recorded fields and relationships, not just counts. Facts retain provenance, verification, owner, observation time, approval, nullable confidence, and evidence notes. Approval metadata outside the snapshot may change; `profile_snapshot` and its associated fact rows cannot. Profile approval never changes unknown facts to confirmed.

Generation serializes writes per tenant, allocates a unique version, copies all active records and facts, and records a discovery run. Failure rolls back the snapshot while retaining a failed run; it does not consume a version. JSON and PDF use the selected stored snapshot, never the latest inventory. Exports are audited and use `Cache-Control: no-store`.

PDF rendering escapes user content and rejects all local-file and network resource fetches. The Linux image includes native rendering libraries. Rendering unavailability returns 503 with JSON still accessible.

## Errors and observability

Validation returns 400/422; invalid sessions return 401; bounded-body rejection returns 413; stale or conflicting writes return 409. Database failures return a generic 503 without SQL or credentials. Check the inventory before resubmitting an interrupted mutation.

Responses include a generated `X-Request-ID`. Backend request logs contain only that ID, method, route template, status, and elapsed time. They omit tokens, cookies, bodies, and raw path parameters. FastAPI OpenTelemetry instrumentation creates spans; no external collector or exporter is configured. `/health` is a liveness endpoint, not a database readiness check.
