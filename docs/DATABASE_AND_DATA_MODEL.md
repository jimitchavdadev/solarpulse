# Database and Data Model — SolarPulse: Renewable Energy Monitoring (EN03)

**Verification Status:** `IMPLEMENTED AND VERIFIED`

## 1. Database Technology
- Infrastructure images: timescale/timescaledb-ha:pg16

## 2. Detected Entities / Tables
- `users`
- `plants`
- `inverters`
- `inverter_telemetry`
- `maintenance_tickets`

## 3. Entity Relationship Diagram
```mermaid
erDiagram
    users {
        int id PK
    }
    plants {
        int id PK
    }
    inverters {
        int id PK
    }
    inverter_telemetry {
        int id PK
    }
    maintenance_tickets {
        int id PK
    }
```

## 4. Migrations & Seed Data
- Schema creation and seed data are executed during service startup or via project migration commands documented in `DEVELOPMENT_AND_SETUP.md`.
