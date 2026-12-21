# Testing and Quality — SolarPulse: Renewable Energy Monitoring (EN03)

**Verification Status:** `REMEDIATED AND VERIFIED`

## Test Suites
- `backend/tests/test_solarpulse.py` — Pytest unit + async integration tests (analytics, config secret validation, health/overview/history, auth/RBAC, fault deduplication, ticket lifecycle, Prometheus `/metrics`)
- `frontend/src/tests/pr.test.ts` — Vitest unit tests for PR, efficiency, slope formatting, and fault badges
- `frontend/e2e/solarpulse.spec.cjs` — Playwright E2E suite against live FastAPI (`8103`) + PostgreSQL + Vite (`3103`)

## Commands
- `cd backend && .venv/bin/python -m pytest -v --cov=app --cov-report=term-missing`
- `cd frontend && npm test && npm run build`
- `make lint-lines`
