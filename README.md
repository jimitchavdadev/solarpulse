# SolarPulse — Renewable Energy Monitoring

SolarPulse monitors utility-scale solar plants, inverter efficiency, IEC 61724 Performance Ratio (PR), `scikit-learn` degradation trends, and maintenance ticket lifecycles.

## Stack
- **Frontend:** Vue 3 (`<script setup lang="ts">`) + TypeScript + Vite
- **Backend:** FastAPI + SQLAlchemy Async (`asyncpg` / `aiosqlite`) + NumPy + `scikit-learn` + Prometheus client
- **Database:** PostgreSQL / TimescaleDB (Docker) or SQLite (local dev/tests)

## Demo Accounts
- **Engineer (read/write):** `engineer@solarpulse.io` / `SolarPass123!`
- **Viewer (read-only):** `viewer@solarpulse.io` / `ViewerPass123!`

## Verification Commands
- `make test-backend`
- `make test-frontend`
- `make lint-lines`
