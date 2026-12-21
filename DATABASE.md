# SolarPulse — Database Design

Five core tables defined in `backend/app/models.py` and `infra/db/init.sql`:
- `users` (auth identity + RBAC role)
- `plants` (site code, name, region, DC capacity, tilt angle, commissioned timestamp)
- `inverters` (plant FK, serial number, model, rated kW, operational status)
- `inverter_telemetry` (time-series irradiance, DC/AC power, module temp, efficiency, PR, fault code; TimescaleDB hypertable with 1-day chunks and 7-day compression in `init.sql`)
- `maintenance_tickets` (inverter FK, title, severity, status, notes, created/updated timestamps)
