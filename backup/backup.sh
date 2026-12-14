#!/bin/sh
# Scheduled PostgreSQL backup. Usage: backup.sh        (loop, runs forever)
#                                     backup.sh once   (one backup now)
set -e
export PGPASSWORD="$(cat /run/secrets/db_password)"
INTERVAL="${BACKUP_INTERVAL_SECONDS:-3600}"
KEEP=10

do_backup() {
  f="/backups/shopsphere_$(date +%Y%m%d_%H%M%S).sql.gz"
  pg_dump -h postgres -U "$POSTGRES_USER" "$POSTGRES_DB" | gzip > "$f"
  echo "backup written: $f"
  # keep only the newest $KEEP backups
  ls -1t /backups/*.sql.gz | tail -n +$((KEEP + 1)) | xargs -r rm --
}

if [ "$1" = "once" ]; then
  do_backup
  exit 0
fi

while true; do
  do_backup
  sleep "$INTERVAL"
done
