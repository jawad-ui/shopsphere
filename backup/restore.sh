#!/bin/sh
# Restore the newest backup (or a given file). Usage: restore.sh [/backups/file.sql.gz]
set -e
export PGPASSWORD="$(cat /run/secrets/db_password)"
FILE="${1:-$(ls -1t /backups/*.sql.gz | head -n 1)}"
echo "restoring from: $FILE"
psql -h postgres -U "$POSTGRES_USER" -d "$POSTGRES_DB" -v ON_ERROR_STOP=1 \
  -c "DROP SCHEMA public CASCADE; CREATE SCHEMA public;"
gunzip -c "$FILE" | psql -h postgres -U "$POSTGRES_USER" -d "$POSTGRES_DB" -v ON_ERROR_STOP=1 -q
echo "restore finished"
