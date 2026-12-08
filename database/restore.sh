#!/bin/bash

docker compose exec -T db psql -U postgres alpine < backups/alpine_backup.sql

echo "Restore erfolgreich abgeschlossen."
