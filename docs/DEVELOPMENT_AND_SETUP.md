# Development and Setup — SolarPulse: Renewable Energy Monitoring (EN03)

**Verification Status:** `REMEDIATED AND VERIFIED`

## 1. Environment Variables (`.env.example`)
- `APP_ENV=development`
- `SECRET_KEY=solarpulse-dev-secret-change-in-prod-32chars`
- `DATABASE_URL=postgresql+asyncpg://solarpulse:solarpulse_dev@localhost:5413/solarpulse`
- `CORS_ORIGINS=http://localhost:3103,http://127.0.0.1:3103`
- `AUTO_SEED_DEMO=true`

## 2. Local Development
1. Backend: `cd backend && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt -r requirements-dev.txt && .venv/bin/uvicorn app.main:app --port 8103`
2. Frontend: `cd frontend && npm install && npm run dev` (serves `http://localhost:3103` with `/api` proxied to `127.0.0.1:8103`)
3. Demo accounts: `engineer@solarpulse.io` / `SolarPass123!` and `viewer@solarpulse.io` / `ViewerPass123!`
