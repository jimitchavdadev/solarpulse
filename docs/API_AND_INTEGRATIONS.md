# API and Integrations — SolarPulse: Renewable Energy Monitoring (EN03)

**Verification Status:** `REMEDIATED AND VERIFIED`

## 1. API Architecture
JSON-over-HTTP REST API built with FastAPI + Pydantic v2 + async SQLAlchemy, plus Prometheus `/metrics`.

## 2. Endpoints
- `GET /api/v1/health` — Executes `SELECT 1` database check and returns service/database status.
- `POST /api/v1/auth/login` — Verifies Argon2 password hash and returns HS256 JWT (`access_token`, `email`, `full_name`, `role`).
- `GET /api/v1/auth/me` — Validates bearer token and confirms user existence/role in DB (`401` on invalid/expired token).
- `GET /api/v1/overview` — Returns plant metadata, inverters with latest telemetry and per-inverter degradation slope, fleet chronological degradation slope, and maintenance tickets (supports `ticket_status` and `severity` query filters).
- `GET /api/v1/inverters/{serial_number}/telemetry` — Returns chronological telemetry history (`limit` 1..200) and per-inverter degradation slope (`404` if unknown).
- `POST /api/v1/telemetry` — Requires `engineer` or `admin` role (`401`/`403` otherwise); computes PR/efficiency, classifies faults, updates inverter status, deduplicates open/acknowledged tickets, and increments Prometheus counters.
- `PATCH /api/v1/tickets/{ticket_id}` — Requires `engineer` or `admin` role; transitions ticket status (`open` | `acknowledged` | `resolved`) and updates notes (`404` if missing).
- `GET /metrics` — Prometheus exposition format (`solarpulse_telemetry_ingested_total`, `solarpulse_faults_detected_total`).

## 3. Validation & Error Responses
- Strict Pydantic bounds (`allow_inf_nan=False`, numeric limits, `EmailStr`, `Literal` statuses) return `422 Unprocessable Entity` on invalid payloads.
- Missing resources return `404 Not Found`; missing/invalid auth returns `401 Unauthorized`; unauthorized roles return `403 Forbidden`.
