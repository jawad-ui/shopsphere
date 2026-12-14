# ShopSphere: a secure, scalable and observable Dockerized e-commerce platform

Course project for Virtual Systems and Services (ITL-422), BSIT-8, Bahria University.
Authors: Muhammad Huzaifa Amjad, Jawad ur Rehman.

## Architecture

```
Browser -> Nginx gateway (:8080) -> auth-service
                                 -> catalogue-service x2 -> PostgreSQL, Redis
                                 -> order-service x2     -> PostgreSQL -> notification-service -> MailHog
Prometheus <- cAdvisor        Grafana <- Prometheus        backup container -> PostgreSQL
```

- `frontend` network: Nginx, MailHog, Prometheus, Grafana (published ports)
- `backend` network (internal): databases and services, not reachable from outside
- Named volumes: pgdata, redisdata, backups, promdata, grafanadata
- Secrets: database password, JWT secret, Grafana password (Docker secrets, never committed)

## Run

```powershell
powershell -ExecutionPolicy Bypass -File .\setup.ps1   # creates secrets/ and .env
docker compose up -d --build
```

| What | URL |
|---|---|
| Shop | http://localhost:8080 |
| MailHog (order emails) | http://localhost:8025 |
| Prometheus | http://localhost:9090 |
| Grafana (password in secrets/grafana_password.txt) | http://localhost:3000 |

## Tests

```powershell
.\test.ps1            # functional test + load balancing
.\failure-test.ps1    # kill a replica, check recovery
.\restore-test.ps1    # backup, delete data, restore
docker run --rm -i --network shopsphere_frontend -v "${PWD}/loadtest:/scripts" grafana/k6 run -e BASE=http://nginx /scripts/load.js
```

## Backup

A backup container runs `pg_dump` every hour into the `backups` volume (last 10 kept).
Manual backup: `docker compose exec backup sh /scripts/backup.sh once`
Restore latest: `docker compose exec backup sh /scripts/restore.sh`

## CI/CD

`.github/workflows/ci.yml` builds all images, starts the stack, runs smoke tests, and on `main`
pushes the four service images to Docker Hub (needs `DOCKERHUB_USERNAME` and `DOCKERHUB_TOKEN` secrets).
