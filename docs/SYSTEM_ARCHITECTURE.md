# System Architecture — SolarPulse: Renewable Energy Monitoring (EN03)

**Verification Status:** `IMPLEMENTED AND VERIFIED`

## 1. Architectural Style
SolarPulse: Renewable Energy Monitoring follows a decoupled client-server architecture with a dedicated API backend, persistent datastore(s), and an interactive frontend client.

## 2. High-Level Architecture Diagram
```mermaid
flowchart LR
    User["User / Operator"] --> UI["Frontend Client (@vitejs/plugin-vue, jsdom, typescript)"]
    UI -->|HTTP / JSON| API["Backend Service (PyJWT, asyncpg, email-validator)"]
    API --> DB["Data Store (timescale/timescaledb-ha:pg16)"]
```

## 3. Component Responsibilities
- **Frontend:** Located in `frontend/src/App.vue, frontend/src/App.vue.js`, handles user workflows, forms, and live API state rendering.
- **Backend API:** Exposes REST/HTTP endpoints (4 detected) and executes domain logic.
- **Database & Infrastructure:** Provisioned via `docker-compose.yml` (timescale/timescaledb-ha:pg16).

## 4. Error Handling & Recovery
- Input validation errors return HTTP `400` / `422` JSON responses.
- Database schema initialization is idempotent on startup or migration execution.
