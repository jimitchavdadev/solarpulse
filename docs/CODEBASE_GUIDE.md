# Codebase Guide — SolarPulse: Renewable Energy Monitoring (EN03)

**Verification Status:** `REMEDIATED AND VERIFIED`

## 1. Repository Layout
- **Backend (`backend/app/`):**
  - `main.py` — FastAPI app, lifespan initialization, CORS, security headers
  - `core/config.py`, `core/database.py`, `core/security.py` — Settings, async SQLAlchemy engine/session, JWT + RBAC guards
  - `models.py`, `schemas.py`, `analytics.py`, `metrics.py`, `seed.py`
  - `routers/auth.py`, `routers/monitoring.py`, `routers/operations.py`
- **Backend Tests (`backend/tests/`):** `test_solarpulse.py`
- **Frontend (`frontend/src/`):**
  - `App.vue`, `main.ts`, `style.css`, `vite-env.d.ts`
  - `services/api.ts`, `types/solar.ts`, `utils/solar.ts`
  - `components/`: `AppHeader.vue`, `LoginModal.vue`, `PlantSummary.vue`, `InverterGrid.vue`, `TelemetryHistory.vue`, `TelemetryForm.vue`, `TicketPanel.vue`
  - `tests/pr.test.ts` (Vitest) and `frontend/e2e/solarpulse.spec.cjs` (Playwright)
- **Infra:** `docker-compose.yml`, `infra/db/init.sql`, `backend/Dockerfile`, `frontend/Dockerfile`, `frontend/nginx.conf`
