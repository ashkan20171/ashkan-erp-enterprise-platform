# AshkanERP Phase 40 — Production & High Availability Runbook

## Architecture
- Angular production build served by Nginx.
- Nginx proxies `/api` and `/ws` to the stateless FastAPI backend.
- Redis is persistent and available to every backend replica.
- PostgreSQL is the authoritative database.
- Backups remain on the dedicated backup volume.

## Deployment safety
1. Validate the image and migrations in staging.
2. Apply backward-compatible migrations first.
3. Start new backend replicas.
4. Verify `/api/v1/health/live` and `/api/v1/health/ready`.
5. Shift traffic through the reverse proxy.
6. Observe Prometheus/Grafana and OpenTelemetry traces.
7. Roll back application images if error rate or latency breaches the SLO.

## Database HA boundary
Phase 40 does not pretend a single PostgreSQL container is HA. For production, place PostgreSQL behind a managed HA service or a tested primary/standby topology with automated failover.
