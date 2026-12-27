#!/bin/bash
set -e
BACKUP_DIR=./backups
mkdir -p "$BACKUP_DIR"
FILE="$BACKUP_DIR/tea_store_$(date +%Y%m%d_%H%M%S).sql"
docker compose exec -T db pg_dump -U ${POSTGRES_USER:-tea_user} ${POSTGRES_DB:-tea_store} > "$FILE"
echo "Backup saved: $FILE"
