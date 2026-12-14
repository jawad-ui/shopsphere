# Kill one catalogue replica: the site must stay up and the container must restart by itself
$base = "http://localhost:8080"

Write-Host "`n1) Catalogue containers BEFORE"
docker compose ps catalogue-service

Write-Host "`n2) Killing shopsphere-catalogue-service-1 (simulated crash)"
docker exec shopsphere-catalogue-service-1 sh -c "kill 1"

Write-Host "`n3) 20 requests right after the crash"
1..20 | ForEach-Object {
    try { (Invoke-RestMethod -Uri "$base/api/products?q=mouse" -TimeoutSec 5).served_by }
    catch { "FAILED" }
} | Group-Object | Select-Object Count, Name | Format-Table

Write-Host "4) Waiting 20 seconds for the automatic restart..."
Start-Sleep -Seconds 20

Write-Host "`n5) Catalogue containers AFTER (both should be Up again)"
docker compose ps catalogue-service
