#!/bin/bash

mkdir -p backups

docker compose exec -T db pg_dump -U postgres alpine > backups/alpine_backup.sql

echo "Backup erstellt: backups/alpine_backup.sql"
