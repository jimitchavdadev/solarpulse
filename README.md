# SolarPulse — Renewable Energy Monitoring

![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?style=flat-square)
![Vue](https://img.shields.io/badge/Vue-3.5-4FC08D?style=flat-square)
![TypeScript](https://img.shields.io/badge/TypeScript-5.7-3178C6?style=flat-square)
![scikit-learn](https://img.shields.io/badge/Analytics-scikit--learn-F7931E?style=flat-square)
![Playwright](https://img.shields.io/badge/E2E-Playwright-2EAD33?style=flat-square)

SolarPulse monitors utility-scale solar plants, inverter conversion efficiency, Performance Ratio (PR), chronological scikit-learn `LinearRegression` degradation trends, and automated maintenance ticket generation.

---

## Table of Contents

- [Problem Statement & Value Proposition](#problem-statement--value-proposition)
- [Key Capabilities](#key-capabilities)
- [Application Screenshots](#application-screenshots)
- [Technology Stack](#technology-stack)
- [System Architecture](#system-architecture)
- [Major Workflows](#major-workflows)
- [Core Modules](#core-modules)
- [Database & Data Model](#database--data-model)
- [API & Integrations Overview](#api--integrations-overview)
- [Authentication & Security](#authentication--security)
- [Project Directory Structure](#project-directory-structure)
- [Installation & Local Setup](#installation--local-setup)
- [Environment Configuration](#environment-configuration)
- [Running the Application](#running-the-application)
- [Running Automated Tests](#running-automated-tests)
- [Verification Results](#verification-results)
- [Deployment](#deployment)
- [Known Limitations](#known-limitations)
- [Roadmap](#roadmap)
- [Documentation Index](#documentation-index)
- [Contributing](#contributing)

---

## Problem Statement & Value Proposition

Utility-scale PV operators must distinguish true inverter degradation from low-irradiance noise while preventing duplicate maintenance tickets during recurring inverter faults. SolarPulse provides:

1. **Daytime PR & Chronological Degradation Analytics:** Filters daytime readings (`irradiance_w_m2 > 50`) and runs scikit-learn `LinearRegression` over chronological time-series per inverter and fleet-wide.
2. **Fault-to-Status & Ticket Deduplication:** Automatically maps fault codes (`INVERTER_TRIP`, `GRID_OVERVOLTAGE`, `LOW_PR_DEGRADATION`) to inverter operational status and deduplicates active open/acknowledged maintenance tickets.
3. **Role-Gated Operations Console:** Vue 3 + TypeScript console with persistent JWT sessions (`localStorage` + `/auth/me`), history inspection, ticket status transitions, and role-based read-only (`viewer`) vs. write (`engineer`, `admin`) access.

---

## Key Capabilities

| Capability | Implementation Status | Notes |
|---|---|---|
| Plant & inverter KPI overview (`GET /api/v1/overview`) | Implemented & Verified | Includes fleet degradation trend & ticket filters |
| Chronological inverter telemetry history & degradation | Implemented & Verified | `GET /api/v1/inverters/{serial}/telemetry` |
| Telemetry ingestion, PR calculation & fault detection | Implemented & Verified | Protected by `require_role("engineer", "admin")` |
| Maintenance ticket deduplication & lifecycle (`open` -> `acknowledged` -> `resolved`) | Implemented & Verified | `PATCH /api/v1/tickets/{id}` |
| JWT authentication, `/auth/me` & 3-role RBAC | Implemented & Verified | `viewer` (`403` on writes), `engineer`, `admin` |
| Prometheus `/metrics` endpoint | Implemented & Verified | Mounted on FastAPI app |
| MQTT telemetry bridge (`MQTT_ENABLED`) | Config flag only | Not wired to a live broker in runtime |

---

## Application Screenshots

All screenshots below were captured from the live running stack (FastAPI `:8103` + PostgreSQL 18.7 + Vue 3 `:3103`) during automated Playwright E2E execution.

### Fleet Overview Dashboard (`1280x800`)
![SolarPulse Fleet Dashboard](docs/assets/screenshots/fleet-dashboard.png)

### Fault Telemetry, Ticket Creation & Resolution (`1280x800`)
![SolarPulse Fault Ticket Workflow](docs/assets/screenshots/fault-ticket-workflow.png)

### Responsive Tablet (`768x1024`) & Mobile (`375x812`)

| Tablet (`768x1024`) | Mobile (`375x812`) |
|---|---|
| ![SolarPulse Tablet](docs/assets/screenshots/tablet-dashboard.png) | ![SolarPulse Mobile](docs/assets/screenshots/mobile-dashboard.png) |

| Screenshot | Demonstrated State | Verification |
|---|---|---|
| `fleet-dashboard.png` | Initial seeded plant summary, inverter cards, and degradation KPIs | `frontend/e2e/solarpulse.spec.cjs` |
| `fault-ticket-workflow.png` | Engineer session after `INVERTER_TRIP` ingestion & ticket lifecycle update | `frontend/e2e/solarpulse.spec.cjs` |
| `tablet-dashboard.png` | Tablet viewport (`0px` horizontal overflow) | `frontend/e2e/solarpulse.spec.cjs` |
| `mobile-dashboard.png` | Mobile viewport (`0px` horizontal overflow) | `frontend/e2e/solarpulse.spec.cjs` |

---

## Technology Stack

- **Frontend:** Vue 3.5 (Composition API `<script setup>`), TypeScript 5.7, Vite 6, Vitest 3, Playwright
- **Backend:** Python 3.14, FastAPI, SQLAlchemy 2.0 (async), PyJWT, `pwdlib[argon2]`, Pandas 2.2+, scikit-learn 1.6+, `prometheus-client`
- **Database:** PostgreSQL (`asyncpg`) / TimescaleDB (`docker-compose.yml` + `infra/db/init.sql`)

---

## System Architecture

```mermaid
flowchart LR
    UI["Vue 3 Console (:3103)"] -->|"/api/v1/* + JWT"| API["FastAPI Backend (:8103)"]
    API -->|"asyncpg / SQLAlchemy"| DB["PostgreSQL / TimescaleDB (:5413)"]
    API -->|"scikit-learn"| ML["PR & Degradation Analytics"]
```

---

## Major Workflows

1. **Fleet Monitoring & History Switching:** Users inspect plant capacity, inverter efficiency/PR, and switch between inverter serials to view chronological telemetry history.
2. **RBAC Login & Reload Persistence:** Users sign in via `LoginModal.vue`; `viewer` accounts see disabled write controls and receive `403` on write APIs, while `engineer`/`admin` sessions persist across page reloads via `localStorage` + `/auth/me`.
3. **Fault Ingestion & Ticket Lifecycle:** Engineers submit telemetry (e.g., `INVERTER_TRIP`); SolarPulse updates `Inverter.status`, opens/deduplicates a maintenance ticket, and supports transitioning tickets through `open` -> `acknowledged` -> `resolved` with severity/status filters.

---

## Core Modules

- `backend/app/analytics.py` — PR computation, fault-to-status mapping, and chronological daytime `LinearRegression` degradation calculation.
- `backend/app/routers/` — Modular FastAPI routers (`auth.py`, `monitoring.py`, `tickets.py`).
- `backend/app/core/` — `config.py` (production secret validation), `database.py`, `security.py` (Argon2 + HS256 JWT + RBAC).
- `frontend/src/components/` — `AppHeader.vue`, `PlantSummary.vue`, `InverterGrid.vue`, `TelemetryHistory.vue`, `TelemetryForm.vue`, `TicketPanel.vue`, `LoginModal.vue`.

---

## Database & Data Model

Five core tables defined in `backend/app/models.py` and `infra/db/init.sql`:

- `users`: Auth identity and RBAC role (`viewer`, `engineer`, `admin`).
- `plants`: Site code, name, region, DC capacity, tilt angle, commissioned timestamp.
- `inverters`: Plant FK, `serial_number`, `model`, `rated_kw`, `status`.
- `inverter_telemetry`: Time-series irradiance, DC/AC power, module temperature, efficiency, PR, `fault_code`.
- `maintenance_tickets`: Inverter FK, `title`, `severity`, `status`, `notes`, timestamps.

---

## API & Integrations Overview

Base URL: `/api/v1` (plus `/metrics`). Full reference in [API.md](API.md).

- `GET /api/v1/health`, `POST /api/v1/auth/login`, `GET /api/v1/auth/me`
- `GET /api/v1/overview` (optional `ticket_status`, `severity`)
- `GET /api/v1/inverters/{serial_number}/telemetry`
- `POST /api/v1/telemetry` (`engineer`/`admin`)
- `PATCH /api/v1/tickets/{ticket_id}` (`engineer`/`admin`)
- `GET /metrics`

---

## Authentication & Security

- Argon2 password hashing + HS256 JWT with `type`/`iat`/`exp` claims and DB user existence check.
- `Settings.validate_production_secret()` prevents running in production with default dev `SECRET_KEY`.
- `CORSMiddleware` restricted via `CORS_ORIGINS`, plus `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy` headers.

---

## Project Directory Structure

```text
solarpulse/
├── backend/
│   ├── app/
│   │   ├── core/            # Config, async DB, Argon2/JWT security
│   │   ├── routers/         # Auth, monitoring, ticket endpoints
│   │   ├── analytics.py     # PR & LinearRegression degradation
│   │   ├── models.py        # SQLAlchemy models
│   │   └── seed.py          # Idempotent demo seeding
│   └── tests/               # Pytest + coverage suite
├── frontend/
│   ├── e2e/                 # Playwright full-stack E2E suite
│   └── src/                 # Vue 3 SFCs, services/api.ts, types/, Vitest tests
├── infra/db/init.sql        # TimescaleDB DDL
├── docs/                    # Architecture, API, & 8 audit/quality reports
├── docker-compose.yml       # PostgreSQL/TimescaleDB + FastAPI + Nginx Vue UI
└── Makefile                 # Test & <=200-line lint automation
```

---

## Installation & Local Setup

```bash
cp .env.example .env

# Backend setup
cd backend
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt

# Frontend setup
cd ../frontend
npm install
```

---

## Environment Configuration

Key variables in `.env.example`:

- `APP_ENV` (`development` | `production`), `SECRET_KEY`
- `DATABASE_URL` (`postgresql+asyncpg://solarpulse:solarpulse_dev@localhost:5413/solarpulse`)
- `CORS_ORIGINS` (`http://localhost:3103,http://127.0.0.1:3103`)
- `AUTO_SEED_DEMO=true`

---

## Running the Application

### Local Development
```bash
# Terminal 1: FastAPI Backend
cd backend && .venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8103

# Terminal 2: Vue 3 Frontend
cd frontend && npm run dev
```

### Docker Compose
```bash
docker compose up --build -d
```

---

## Running Automated Tests

```bash
# 1. Source line-limit check (<=200 lines/file)
make lint-lines

# 2. Backend pytest + coverage
cd backend && .venv/bin/python -m pytest -v --cov=app --cov-report=term-missing

# 3. Frontend unit tests & build
cd frontend && npm test && npm run build

# 4. Live Playwright E2E (with FastAPI :8103 + Vite :3103 running)
cd frontend && npx playwright test -c playwright.config.cjs
```

---

## Verification Results

Observed on branch `audit/remediation`:

- **Line-Length Gate (`make lint-lines`):** `OK: all source/config files <= 200 lines` (exit `0`).
- **Backend (`pytest`):** `5 passed in 40.74s`, **99% total coverage** (367 statements, 2 missed).
- **Frontend (`vitest` & `vue-tsc`/`vite build`):** `3/3` Vitest tests passed (`8.10s`); `vue-tsc -b && vite build` succeeded with `0` TypeScript errors (`92.09 kB` JS bundle).
- **Live Playwright E2E (`playwright.config.cjs`):** `1 passed (20.5s)` against live FastAPI `:8103` + PostgreSQL 18.7 (`solarpulse_audit`) + Vite `:3103` (`0` HTTP 5xx, `0` unexpected console errors, `0px` overflow at `1280x800`, `768x1024`, `375x812`).

---

## Deployment

Containerized deployment is defined in `docker-compose.yml` (`timescale/timescaledb-ha:pg16`, FastAPI backend, Nginx-served Vue 3 frontend with `/api/` proxy in `frontend/nginx.conf`).

---

## Known Limitations

- Alembic database migrations are not yet configured (schema is initialized via SQLAlchemy metadata / `infra/db/init.sql`).
- Full `docker compose up --build` (TimescaleDB hypertable compression) was not executed on the host because host PostgreSQL 18.7 lacks the `timescaledb` extension.

---

## Roadmap

- Add Alembic migrations for versioned schema evolution.
- Add live MQTT broker ingestion worker if field telemetry gateways are connected.

---

## Documentation Index

- **Audit & Quality Reports:** [AUDIT_REPORT.md](docs/AUDIT_REPORT.md) · [FEATURE_VERIFICATION_MATRIX.md](docs/FEATURE_VERIFICATION_MATRIX.md) · [DEFECT_REGISTER.md](docs/DEFECT_REGISTER.md) · [E2E_TEST_REPORT.md](docs/E2E_TEST_REPORT.md) · [SECURITY_AUDIT.md](docs/SECURITY_AUDIT.md) · [CODE_QUALITY_REPORT.md](docs/CODE_QUALITY_REPORT.md) · [REMEDIATION_REPORT.md](docs/REMEDIATION_REPORT.md) · [FINAL_QUALITY_REPORT.md](docs/FINAL_QUALITY_REPORT.md)
- **Technical Guides:** [API.md](API.md) · [DATABASE.md](DATABASE.md) · [DEVELOPMENT.md](DEVELOPMENT.md) · [TESTING.md](TESTING.md) · [DEPLOYMENT.md](DEPLOYMENT.md) · [SYSTEM_DESIGN.md](SYSTEM_DESIGN.md)

---

## Contributing

1. Branch from `dev`.
2. Keep all source files `<= 200` lines (`make lint-lines`).
3. Verify `pytest`, `vitest`, `vue-tsc`, `vite build`, and Playwright E2E pass before opening a PR.

## License

Copyright 2026 Jimit Chavda. Licensed under the [Apache License, Version 2.0](LICENSE).
