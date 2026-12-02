#!/bin/bash
set -euo pipefail
psql --username "$POSTGRES_USER" --dbname postgres \
  --set=owner_password="$AXION_OWNER_PASSWORD" \
  --set=app_password="$AXION_APP_PASSWORD" \
  --set=keycloak_password="$KEYCLOAK_DB_PASSWORD" <<'SQL'
CREATE ROLE axion_owner LOGIN PASSWORD :'owner_password';
CREATE ROLE axion_app LOGIN PASSWORD :'app_password' NOSUPERUSER NOBYPASSRLS;
CREATE ROLE keycloak_owner LOGIN PASSWORD :'keycloak_password';
CREATE DATABASE axion OWNER axion_owner;
CREATE DATABASE axion_test OWNER axion_owner;
CREATE DATABASE keycloak OWNER keycloak_owner;
SQL
