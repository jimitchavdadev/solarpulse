# Deployment and Operations — SolarPulse: Renewable Energy Monitoring (EN03)

**Verification Status:** `REMEDIATED AND VERIFIED`

## 1. Containerized Infrastructure (`docker-compose.yml`)
- `db`: `timescale/timescaledb-ha:pg16` initialized via `infra/db/init.sql` (5 tables + hypertable + compression policy)
- `api`: FastAPI (`8103`), exposes `/api/v1/health` and Prometheus `/metrics`
- `web`: Nginx `1.27-alpine` (`3103 -> 80`) serving Vite production bundle and proxying `/api/` to `http://api:8103` via `frontend/nginx.conf`

## 2. Production Requirements
- Set `APP_ENV=production` and a unique 32+ character `SECRET_KEY` (enforced on startup).
- Configure `CORS_ORIGINS` to the deployed web origin(s) and set `AUTO_SEED_DEMO=false` once initial users/assets exist.
