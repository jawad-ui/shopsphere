# Creates the secret files and .env (safe to run again). Secrets are NOT committed to Git.
if (!(Test-Path secrets)) { New-Item -ItemType Directory secrets | Out-Null }

if (!(Test-Path secrets/db_password.txt)) {
    [guid]::NewGuid().ToString("N") | Set-Content -NoNewline secrets/db_password.txt
    Write-Host "created secrets/db_password.txt"
}
if (!(Test-Path secrets/jwt_secret.txt)) {
    ([guid]::NewGuid().ToString("N") + [guid]::NewGuid().ToString("N")) | Set-Content -NoNewline secrets/jwt_secret.txt
    Write-Host "created secrets/jwt_secret.txt"
}
if (!(Test-Path secrets/grafana_password.txt)) {
    [guid]::NewGuid().ToString("N").Substring(0,16) | Set-Content -NoNewline secrets/grafana_password.txt
    Write-Host "created secrets/grafana_password.txt (Grafana login: password is in secrets/grafana_password.txt)"
}
if (!(Test-Path .env)) {
    Copy-Item .env.example .env
    Write-Host "created .env"
}
Write-Host "Setup done."
