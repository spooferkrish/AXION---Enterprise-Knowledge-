# Local operations and recovery

Run commands from the repository root. `node scripts/setup.mjs` preserves existing `.env`; regenerating secrets against an existing volume does not change database passwords. The volume stores both AXION and Keycloak databases, including identity subjects referenced by workspace users.

## Updating

Back up populated data first. Build both images, then run `docker compose up -d`. The one-shot migration service applies ordered Alembic migrations before the backend starts. To inspect migration status, use `docker compose run --rm migrate alembic current` or `docker compose run --rm migrate alembic heads`.

Migrations use `axion_owner`; the application uses `axion_app`, which is neither owner nor superuser and cannot bypass forced row security. Do not give runtime the migration credentials. Initial provisioning also creates the separate `axion_test` database. For older volumes missing that database, create it once with `docker compose exec -T postgres createdb -U postgres -O axion_owner axion_test` before test migration.

Keycloak imports a realm only when it does not already exist. After changing the tracked public client configuration, run `node scripts/sync-keycloak.mjs`. It updates that client from the realm file while preserving users and other realm settings. It is restricted to the local Keycloak service.

## Backups

Stop writers for a coordinated backup of company and identity data:

```sh
docker compose stop frontend backend keycloak
node scripts/backup.mjs
docker compose up -d
```

The script writes PostgreSQL custom archives for `axion` and `keycloak` under a timestamped, ignored `.backups` directory. Whole-instance backup uses the local PostgreSQL administrator because forced RLS restricts even table owners; application credentials cannot perform this operation. It streams binary output directly to files, avoiding PowerShell text conversion. Failed archives keep no misleading completed filename. Protect these files as sensitive enterprise data, and retain an encrypted off-device copy together with a separate secure copy of `.env`.

Verify a backup using its printed directory:

```sh
node scripts/restore-check.mjs .backups/TIMESTAMP
```

This creates uniquely named temporary databases, restores both archives with errors treated as failures, reads company/profile/fact/audit and identity counts, and removes only the databases it created. It never overwrites the working databases. A successful dump alone is not proof of recovery; perform this check after important backups.

For an actual recovery, provision a separate PostgreSQL instance with the same roles, restore both archives there using `pg_restore -U postgres --exit-on-error -d DATABASE`, and verify the restored data before changing application connection settings. Preserve Keycloak subjects and the issuer/client configuration. Keep the old instance until sign-in, tenant access, approved profile exports, and audit history have been verified against the restored instance. Use the restore-check script's binary file-descriptor handling on Windows.

Prefer restoring a verified pre-upgrade backup into a separate instance when rolling back populated data. Migration downgrades may drop newly introduced tables; they are not a substitute for a backup.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| Sign-in is temporarily unavailable | Wait for `http://localhost:8080/realms/axion/.well-known/openid-configuration`; inspect Keycloak container logs locally |
| Sign-in callback fails | Use `localhost:3000` consistently; issuer and registered redirect URI must match |
| Logout rejects a redirect | Run `node scripts/sync-keycloak.mjs` after updating the tracked client |
| Native Windows PDF unavailable | Run the Docker backend with its bundled Pango libraries |
| Database returns 503 | Check PostgreSQL health and `.env` compatibility; reload before retrying a save |
| Company is absent | Verify active membership; being an enterprise employee does not grant AXION access |
| Record returns 409 | Reload its current revision or reassign active dependencies before archiving |

Do not publish `.env`, full container configuration, tokens, database URLs, or database exception traces. `node scripts/rotate-runtime-password.mjs` rotates the local runtime password and updates `.env` atomically; recreate the backend afterward with `docker compose up -d --force-recreate backend`.

The local stack is not a production deployment: Keycloak runs in development mode over local HTTP, SMTP invitations/password-reset delivery are not configured, and no external connectors or telemetry exporters are enabled.
