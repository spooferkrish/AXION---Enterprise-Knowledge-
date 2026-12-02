# AXION — Enterprise Discovery

Phase 0 records a company's people, organization, applications, access rules, data sources, workflows, and governance. Administrators review evidence and generate immutable, versioned Digital Environment Profiles (DEP), exportable as JSON and PDF.

This is the local discovery MVP described in [the roadmap](AXION_Phase0_Roadmap.md). It inventories the environment without reading company documents or opening external connections.

## Start locally

Requires Docker Desktop with Linux containers, Docker Compose, and Node.js 22. Run from the repository root:

```sh
node scripts/setup.mjs
docker compose build backend
docker compose build frontend
docker compose up -d
```

Open **http://localhost:3000**. Keycloak may need two or three minutes on its first start. Choose **Create your workspace → Register**, create an account with a password of at least 12 characters, and create your company. Alternatively, **Try a demo company** creates a separate, clearly labeled synthetic company with 100 employees.

The setup script creates local credentials in ignored `.env` and preserves existing values. Keep that file private and backed up securely. The normal application never needs the Keycloak administrator account.

| Service | Local address |
| --- | --- |
| AXION | http://localhost:3000 |
| FastAPI documentation | http://localhost:8000/docs |
| API liveness | http://localhost:8000/health |
| Keycloak | http://localhost:8080 |

All published ports bind to the local machine. Stop with `docker compose stop`; start again with `docker compose up -d`. Company and identity data live in the persistent PostgreSQL volume. `docker compose down -v` deletes that data; it is not a restart command.

## Discover your company

1. Complete the company profile, organizational units, branches, and departments.
2. Add employees or preview and confirm an employee CSV import. Record department memberships, managers, identity providers, and enterprise accounts.
3. Inventory applications and their business and technical owners. Record groups, enterprise roles, and resource permissions; inspect the access matrix.
4. Register data sources with classification, residency, privacy, and retention information. Document workflow steps and governance policies.
5. Use **Evidence**, **Approvals**, and **Discovery report** to review provenance, unknown facts, missing ownership, and unverified access.
6. Generate a DEP, review its sections, record an administrator decision, and export the selected version. Later inventory changes never rewrite an earlier snapshot.

Integration requests and consent are recorded for audit purposes. Granting consent does not initiate a connection. Employee roles describe the company environment; they never grant access to AXION itself.

Administrators manage AXION access in **Workspace members**. A colleague first signs in and shares their UUID from **Your account**. Editors can maintain discovery and generate drafts. Viewers can read and export approved profiles. Revoked memberships stop authorizing subsequent requests, even if their login token remains valid. A workspace must retain one active administrator.

## Validate

The backend tests use PostgreSQL with the restricted runtime role, not SQLite or an owner account:

```sh
docker compose --profile test run --rm test-migrate
docker compose --profile test run --rm test
```

For local frontend development and browser checks:

```sh
cd frontend
npm ci
npm run typecheck
npm run build
npm run test:e2e
```

Windows browser checks use installed Microsoft Edge. Linux requires `npx playwright install --with-deps chromium`. The browser suite waits for Keycloak readiness. With Docker services already running, it tests those services; otherwise, it starts the local backend against `axion_test` and the built frontend. Browser checks create disposable users and workspaces in the selected database.

To require the 100-person PDF export in browser checks against Docker, set `AXION_PDF_AVAILABLE=1` before `npm run test:e2e`. Native Windows backend development omits PDF rendering; Docker supplies the required Linux libraries. JSON export remains available.

Python development requires Python 3.12 and `.venv` with `backend/requirements.txt` installed. From the root, use `node scripts/backend.mjs migrate-test`, `node scripts/backend.mjs test -q`, and `node scripts/backend.mjs serve-test`. `serve` and `migrate` target the main `axion` database. For Next.js development, run `node scripts/frontend.mjs dev` from the root. These scripts load private local credentials without placing them in command arguments.

## Handoff

- [Verified acceptance and limitations](docs/acceptance.md)
- [Operations, backups, and recovery](docs/operations.md)
- [API and export contract](docs/api.md)
- [Database and tenant isolation](docs/database/design.md)
- [Architecture decisions](docs/architecture/decisions.md)
- [Forty-commit delivery ledger](docs/implementation.md)

Public deployment, live connectors, document ingestion, AI answering, vector databases, and the Digital Environment Graph belong to later phases. This Compose stack uses Keycloak development mode and local HTTP; internet deployment requires a separate production configuration.
