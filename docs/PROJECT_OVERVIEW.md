# Project Overview — SolarPulse: Renewable Energy Monitoring (EN03)

**Verification Status:** `REMEDIATED AND VERIFIED`

## 1. Purpose & Problem Statement
- **Project ID:** `EN03`
- **Category:** 8. Environmental & Energy Systems
- **Directory:** `solarpulse`

SolarPulse monitors utility-scale solar arrays, inverter AC/DC conversion efficiency, IEC 61724 Performance Ratio (PR), chronological `scikit-learn` linear-regression degradation slopes, fault classification, and maintenance ticket lifecycles.

## 2. Core Value Proposition & Main Features
- **Backend dependencies:** PyJWT, aiosqlite, asyncpg, email-validator, fastapi, numpy, prometheus-client, pwdlib[argon2], pydantic-settings, scikit-learn, sqlalchemy[asyncio], uvicorn[standard]
- **Frontend dependencies:** @vitejs/plugin-vue, jsdom, typescript, vite, vitest, vue, vue-tsc
- **Infrastructure containers:** timescale/timescaledb-ha:pg16, Python 3.12 backend, Nginx 1.27 + Vue 3 frontend
- **API Endpoints:** 7 REST endpoints (`/api/v1/*`) + `/metrics`
- **Data Entities / Tables:** 5 (`users`, `plants`, `inverters`, `inverter_telemetry`, `maintenance_tickets`)

## 3. Target Users & Roles
- **Engineers (`engineer` / `admin`):** Authenticate via JWT, ingest inverter telemetry, diagnose faults, and acknowledge/resolve/reopen maintenance tickets.
- **Viewers (`viewer`):** Read-only operational visibility across plant KPIs, telemetry history, degradation trends, and ticket status.
