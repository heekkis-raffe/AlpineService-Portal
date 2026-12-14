#!/bin/bash
set -e
APP_PW=$(cat /run/secrets/db_app_password)
psql -v ON_ERROR_STOP=1 -v app_pw="$APP_PW" -U "$POSTGRES_USER" -d "$POSTGRES_DB" <<'EOSQL'
CREATE ROLE api_user LOGIN PASSWORD :'app_pw';
EOSQL
