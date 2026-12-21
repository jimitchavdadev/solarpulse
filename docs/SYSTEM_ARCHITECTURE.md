# System Architecture — SolarPulse: Renewable Energy Monitoring (EN03)

**Verification Status:** `REMEDIATED AND VERIFIED`

```mermaid
flowchart LR
    User["Operator / Viewer"] --> UI["Vue 3 + TypeScript SPA (Vite / Nginx)"]
    UI -->|"/api/v1/* (Proxy)"| API["FastAPI Service (async SQLAlchemy + scikit-learn)"]
    API --> DB["PostgreSQL / TimescaleDB or SQLite"]
    API -->|"/metrics"| Prom["Prometheus Scrape"]
```

- **Frontend:** Relative `/api/v1/*` calls proxied by Vite (`3103` -> `8103`) in dev and Nginx (`80` -> `api:8103`) in Docker, with optional `VITE_API_BASE_URL`.
- **Backend:** Modular FastAPI routers (`auth`, `monitoring`, `operations`, `metrics`), Pydantic v2 validation, Argon2 + HS256 JWT RBAC, and `scikit-learn` linear regression.
- **Database:** SQLAlchemy Async ORM aligned with `infra/db/init.sql` (including `users`, `plants`, `inverters`, `inverter_telemetry` hypertable, and `maintenance_tickets`).
