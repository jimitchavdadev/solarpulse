# Database and Data Model — SolarPulse: Renewable Energy Monitoring (EN03)

**Verification Status:** `REMEDIATED AND VERIFIED`

## 1. Database Technology
- **Production / Container:** PostgreSQL 16 + TimescaleDB (`timescale/timescaledb-ha:pg16` via `infra/db/init.sql`)
- **Verified Local RDBMS:** PostgreSQL 18.7 (`asyncpg`) and SQLite (`aiosqlite`)

## 2. Entities / Tables & Constraints
- `users`: `id` (PK), `email` (UNIQUE), `full_name`, `hashed_password`, `role`
- `plants`: `id` (PK), `code` (UNIQUE), `name`, `region`, `dc_capacity_kw` (`CHECK > 0`), `tilt_deg`, `commissioned_at`
- `inverters`: `id` (PK), `plant_id` (FK `plants.id` CASCADE), `serial_number` (UNIQUE), `model`, `rated_kw` (`CHECK > 0`), `status`
- `inverter_telemetry`: `id`, `inverter_id` (FK `inverters.id` CASCADE), `recorded_at`, `irradiance_wm2` (`>= 0`), `dc_power_kw` (`>= 0`), `ac_power_kw` (`>= 0`), `module_temp_c`, `efficiency_pct`, `performance_ratio`, `fault_code`; indexed on `(inverter_id, recorded_at)` and configured as a 1-day chunk TimescaleDB hypertable in `infra/db/init.sql`
- `maintenance_tickets`: `id` (PK), `inverter_id` (FK `inverters.id` CASCADE), `title`, `severity`, `status`, `notes`, `created_at`, `updated_at`; indexed on `(inverter_id, status)`

## 3. Entity Relationship Diagram
```mermaid
erDiagram
    plants ||--o{ inverters : owns
    inverters ||--o{ inverter_telemetry : records
    inverters ||--o{ maintenance_tickets : triggers
    users {
        int id PK
        string email UK
        string full_name
        string role
    }
    plants {
        int id PK
        string code UK
        string name
        string region
        float dc_capacity_kw
        float tilt_deg
    }
    inverters {
        int id PK
        int plant_id FK
        string serial_number UK
        string model
        float rated_kw
        string status
    }
    inverter_telemetry {
        int id PK
        int inverter_id FK
        datetime recorded_at
        float irradiance_wm2
        float dc_power_kw
        float ac_power_kw
        float performance_ratio
        string fault_code
    }
    maintenance_tickets {
        int id PK
        int inverter_id FK
        string title
        string severity
        string status
        text notes
    }
```
