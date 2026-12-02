# Phase 0 decisions

- Local Docker Compose; no public deployment, live connectors, document ingestion, graph/vector stores or AI answering.
- Modular FastAPI monolith; Next.js presentation; SQLAlchemy/Alembic/PostgreSQL persistence; Keycloak identity and Casbin authorization.
- Admin: membership, discovery, review, exports and audits. Editor: discovery and draft generation. Viewer: approved DEP only. Enterprise roles and ownership never grant AXION privileges.
- OIDC authorization code + PKCE. Browser tokens remain in server-controlled HttpOnly cookies. Validate issuer, audience, expiry, signature and membership on every protected backend request. CSRF protection on browser mutations.
- API root /api. Validate all input with Pydantic. Lists use bounded limit/offset with total. Stale updates return 409. Foreign-tenant resources return 404. Unauthorized actions return 403.
- Empty discovery scores 0. Completeness uses a documented fixed checklist; verification is reported separately. No automatic inference or confidence assignment.
- CSV is employee-only, create-only, previewed and atomic. No email invitations; administrators add an existing AXION account UUID.
- Follow supplied palette: #000A07, #07614D, #28A68A, #8ADBC9, #F0F7F5. Clearly identify the demo company; counts are computed from stored records.
- Each domain owns its models and validated inputs. Reuse transactional persistence and authorization infrastructure; avoid empty repository/service wrappers.
