# SolarPulse Audit Report

**Date:** 2026-12-21  
**Branch:** `audit/remediation` (created from `dev`)  
**Scope:** Full-stack audit, remediation, live browser E2E verification, security review, and quality assessment of `solarpulse` (`backend/`, `frontend/`, `infra/`, `docs/`).

## 1. Executive Summary
At baseline, SolarPulse had a working minimal skeleton (`1` backend pytest, `1` frontend Vitest, `4` API endpoints, single `App.vue` component), but exhibited critical functional, security, schema, repository-hygiene, and documentation gaps:
- **Repository & Build Hygiene:** Compiled JS files (`App.vue.js`, `main.js`, `pr.test.js`) and `tsconfig.tsbuildinfo` were tracked in git alongside `tsconfig.json` without `"noEmit": true`, and an unignored local SQLite artifact (`backend/solarpulse.db`) existed with leftover test tickets.
- **Backend & Analytics Defects:** `overview()` computed fleet degradation over the *latest cross-sectional inverter snapshot* instead of chronological time-series data; `Plant.tilt_deg`/`commissioned_at` and `users` table were inconsistent between `models.py` and `infra/db/init.sql`; `POST /api/v1/telemetry` allowed any authenticated user regardless of role, never updated `Inverter.status`, and duplicated maintenance tickets on every fault reading; `/metrics` was unmounted despite `prometheus-client` being listed; no ticket transition (`PATCH`) or per-inverter telemetry history endpoint existed.
- **Security Defects:** `allow_origins=["*"]` with wildcard methods/headers, default dev `SECRET_KEY` accepted in production, JWT tokens lacked `type`/`iat` claims and DB user verification, and `LoginReq` did not validate email format.
- **Frontend & UX Defects:** Hardcoded `http://localhost:8103` API URLs (breaking Docker Nginx and reverse-proxied deployments), no API error handling or loading states, non-persisted in-memory JWT token lost on page refresh, hardcoded single-button demo login with no credential inputs or role awareness, no degradation trend or telemetry history UI, no ticket filtering or status updates, missing `<h1>`/skip-link/focus styles, and a missing `/favicon.ico` causing a `404` console error.

All P0, P1, and scoped P2 defects were remediated on `audit/remediation`, verified against both SQLite and live PostgreSQL 18.7 (`solarpulse_audit`), and validated end-to-end in headless Chromium via Playwright across desktop (`1280x800`), tablet (`768x1024`), and mobile (`375x812`) viewports.

## 2. Baseline vs Remediated Snapshot
| Metric | Baseline (`dev`) | Remediated (`audit/remediation`) |
|---|---|---|
| Backend Endpoints | 4 | 7 (`/api/v1/*`) + `/metrics` |
| Backend Tests | 1 passed | 5 passed, 98% coverage (`test_solarpulse.py`) |
| Frontend Unit Tests | 2 passed (duplicated `.ts` + `.js`) | 3 passed (`pr.test.ts` only) |
| Browser E2E Tests | 0 | 1 comprehensive live Playwright suite (`solarpulse.spec.cjs`) |
| Frontend SFCs | 1 (`App.vue`) | 7 modular SFCs (`App.vue` + 6 components) |
| `make lint-lines` (`<= 200` lines) | Passed | Passed (`OK: all source/config files <= 200 lines`) |
| Console / 5xx Errors on Page Load | 1 (`404` favicon) | 0 unexpected console errors, 0 HTTP 5xx |
