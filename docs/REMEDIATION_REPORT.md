# Remediation Report — SolarPulse

## 1. Hygiene & Build Tooling
- Removed tracked compiled artifacts (`frontend/src/App.vue.js`, `frontend/src/main.js`, `frontend/src/tests/pr.test.js`, `frontend/tsconfig.tsbuildinfo`) and deleted leftover `backend/solarpulse.db`.
- Enabled `"noEmit": true` in `frontend/tsconfig.json`, added `frontend/src/vite-env.d.ts`, updated `.gitignore`, and configured `vite.config.ts` with `/api` dev proxy and explicit Vitest test glob (`src/tests/**/*.test.ts`).

## 2. Backend & Database Remediations
- Fixed `analytics.py` efficiency cap (`<= 100%`), daytime PR sample filtering (`pr > 0`), and `fault_to_status_and_severity()` mapping.
- Fixed `monitoring.py` `overview` to compute chronological fleet and per-inverter degradation slopes, return plant metadata, and support `ticket_status`/`severity` filtering.
- Added `GET /api/v1/inverters/{serial_number}/telemetry`, `GET /api/v1/auth/me`, `PATCH /api/v1/tickets/{ticket_id}`, and Prometheus `GET /metrics`.
- Enforced RBAC (`engineer`/`admin` for writes, `403` for `viewer`), ticket deduplication, production `SECRET_KEY` validation, restricted CORS, and security headers.
- Aligned `models.py` and `infra/db/init.sql` (`users`, `plants`, `inverters`, `inverter_telemetry`, `maintenance_tickets`, `CHECK` constraints, and composite indexes).

## 3. Frontend & Container Proxy Remediations
- Migrated API client to relative `/api/v1/*` paths (`frontend/nginx.conf` proxies `/api/` to `http://api:8103` in Docker; Vite proxies `/api` locally).
- Implemented persisted JWT session (`localStorage` + `/auth/me`), accessible `LoginModal`, live PR sparkline + telemetry table, interactive telemetry form with presets, and ticket lifecycle table with filters.
- Fixed CSS grid column sizing (`.two-col`) and added skip link, `:focus-visible`, inline SVG favicon (eliminating `404` console error), and reduced-motion support.
