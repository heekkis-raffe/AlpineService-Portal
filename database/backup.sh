#!/bin/bash
# Aufruf im Repo-Hauptordner: ./database/backup.sh
set -euo pipefail
mkdir -p backups
FILE="backups/alpine_$(date +%F_%H%M%S).sql"
docker compose exec -T db sh -c 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" --clean --if-exists' > "$FILE"
echo "Backup erstellt: $FILE ($(wc -c < "$FILE") Bytes)"
