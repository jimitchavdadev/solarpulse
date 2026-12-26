# SolarPulse — Testing

- **Backend:** `cd backend && .venv/bin/python -m pytest -v --cov=app --cov-report=term-missing`
- **Frontend Unit & Build:** `cd frontend && npm test && npm run build`
- **File Line-Limit Lint (`<= 200` lines):** `make lint-lines`
- **Playwright Live E2E:** Run against live FastAPI (`8103`) and Vite (`3103`) using `frontend/playwright.config.cjs` and `frontend/e2e/solarpulse.spec.cjs`
