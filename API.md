# SolarPulse — API Reference

- `GET /api/v1/health` — Database connectivity and service health
- `POST /api/v1/auth/login` — Authenticate and issue HS256 JWT access token
- `GET /api/v1/auth/me` — Validate current bearer token and return user profile/role
- `GET /api/v1/overview` — Plant summary, inverter KPIs + degradation, fleet degradation trend, and maintenance tickets (optional `ticket_status`, `severity` filters)
- `GET /api/v1/inverters/{serial_number}/telemetry` — Chronological inverter telemetry history and per-inverter degradation trend
- `POST /api/v1/telemetry` — Ingest telemetry, compute PR/efficiency, detect faults, and open/deduplicate maintenance tickets (`engineer`/`admin` JWT required)
- `PATCH /api/v1/tickets/{ticket_id}` — Transition ticket status (`open` / `acknowledged` / `resolved`) and update notes (`engineer`/`admin` JWT required)
- `GET /metrics` — Prometheus text exposition format metrics
