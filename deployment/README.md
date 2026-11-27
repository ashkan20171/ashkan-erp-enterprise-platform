# AshkanERP Production / HA Deployment

Phase 40 provides a production deployment foundation: stateless API replicas, Redis persistence, a production Angular/Nginx container, reverse-proxy routing, health probes and deployment runbooks.

## Start

1. Copy `.env.example` to `.env` and set strong secrets.
2. Run `docker compose -f docker-compose.ha.yml up -d --build`.
3. Scale the API horizontally with `docker compose -f docker-compose.ha.yml up -d --scale backend=3`.
4. Browse `http://localhost:8080`.

The PostgreSQL service remains a single primary in this compose file. True database HA requires an external PostgreSQL HA topology (for example managed HA, Patroni, or a cloud database service) and is intentionally not simulated here.

## Rolling deployment

Build the new image, start new backend replicas, wait for `/api/v1/health/ready`, then retire old replicas. Keep database migrations backward-compatible before switching traffic.
