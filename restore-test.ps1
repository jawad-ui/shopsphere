# Backup -> delete data -> restore -> verify
$count = "SELECT (SELECT count(*) FROM users) AS users, (SELECT count(*) FROM orders) AS orders, (SELECT count(*) FROM products) AS products;"

Write-Host "`n1) Data BEFORE"
docker compose exec -T postgres psql -U shop -d shopsphere -c $count

Write-Host "`n2) Taking a backup"
docker compose exec -T backup sh /scripts/backup.sh once

Write-Host "`n3) DELETING all tables (disaster!)"
docker compose exec -T postgres psql -U shop -d shopsphere -c "DROP TABLE orders, users, products CASCADE;"

Write-Host "`n4) Data AFTER delete (error is expected)"
docker compose exec -T postgres psql -U shop -d shopsphere -c $count

Write-Host "`n5) Restoring from backup"
docker compose exec -T backup sh /scripts/restore.sh

Write-Host "`n6) Data AFTER restore"
docker compose exec -T postgres psql -U shop -d shopsphere -c $count
