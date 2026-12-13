# Quick functional test through the Nginx gateway
$base = "http://localhost:8080"
$json = "application/json"

Write-Host "`n1) Register user"
try {
    Invoke-RestMethod -Method Post -Uri "$base/api/auth/register" -ContentType $json `
      -Body '{"username":"ali","email":"ali@example.com","password":"pass1234"}'
} catch { Write-Host "(user already exists - fine)" }

Write-Host "`n2) Login"
$login = Invoke-RestMethod -Method Post -Uri "$base/api/auth/login" -ContentType $json `
  -Body '{"username":"ali","password":"pass1234"}'
$headers = @{ Authorization = "Bearer $($login.token)" }
Write-Host "token received"

Write-Host "`n3) Products"
$p = Invoke-RestMethod -Uri "$base/api/products"
Write-Host "cache: $($p.cache)   served_by: $($p.served_by)   items: $($p.items.Count)"

Write-Host "`n4) Place order"
Invoke-RestMethod -Method Post -Uri "$base/api/orders" -Headers $headers -ContentType $json `
  -Body '{"items":[{"product_id":1,"quantity":2},{"product_id":3,"quantity":1}]}'

Write-Host "`n5) My orders"
(Invoke-RestMethod -Uri "$base/api/orders" -Headers $headers).orders | Format-Table

Write-Host "`n6) Load balancing (10 requests)"
1..10 | ForEach-Object {
    (Invoke-RestMethod -Uri "$base/api/products?q=mouse").served_by
} | Group-Object | Select-Object Count, Name | Format-Table

Write-Host "Open http://localhost:8025 to see the confirmation email."
