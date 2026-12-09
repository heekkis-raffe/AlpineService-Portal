#!/bin/bash
# Aufruf im Repo-Hauptordner: ./database/restore.sh backups/DATEINAME.sql
set -euo pipefail
FILE="${1:?Aufruf: ./database/restore.sh backups/DATEINAME.sql}"
docker compose exec -T db sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < "$FILE"
echo "Restore abgeschlossen aus: $FILE"
