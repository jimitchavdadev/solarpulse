# Codebase Guide — SolarPulse: Renewable Energy Monitoring (EN03)

**Verification Status:** `IMPLEMENTED AND VERIFIED`

## 1. Directory & File Inventory
Total tracked source/config files (excluding `node_modules`, `.next`, `.git`, build caches): **44**

```text
.dockerignore
.env.example
.gitignore
API.md
CHANGELOG.md
DATABASE.md
DECISIONS.md
DEPLOYMENT.md
DEVELOPMENT.md
Makefile
PROJECT_STATUS.md
README.md
ROADMAP.md
SYSTEM_DESIGN.md
TESTING.md
docker-compose.yml
backend/Dockerfile
backend/pyproject.toml
backend/requirements-dev.txt
backend/requirements.txt
backend/solarpulse.db
backend/app/__init__.py
backend/app/analytics.py
backend/app/main.py
backend/app/models.py
backend/app/core/__init__.py
backend/app/core/config.py
backend/app/core/database.py
backend/app/core/security.py
backend/tests/test_solarpulse.py
frontend/Dockerfile
frontend/index.html
frontend/package-lock.json
frontend/package.json
frontend/tsconfig.json
frontend/tsconfig.tsbuildinfo
frontend/vite.config.ts
frontend/src/App.vue
frontend/src/App.vue.js
frontend/src/main.js
frontend/src/main.ts
frontend/src/tests/pr.test.js
frontend/src/tests/pr.test.ts
infra/db/init.sql
```

## 2. Entry Points & Key Files
- **Frontend entry/pages:**
- `frontend/src/App.vue`
- `frontend/src/App.vue.js`
- **Test suites:**
- `backend/tests/test_solarpulse.py`
- `frontend/src/tests/pr.test.js`
- `frontend/src/tests/pr.test.ts`

## 3. Dependency Management
- **Backend packages:** PyJWT, asyncpg, email-validator, fastapi, pandas, prometheus-client, pwdlib[argon2], pydantic-settings, scikit-learn, sqlalchemy[asyncio], uvicorn[standard]
- **Frontend packages:** @vitejs/plugin-vue, jsdom, typescript, vite, vitest, vue, vue-tsc
