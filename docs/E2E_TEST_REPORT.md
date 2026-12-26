# E2E Test Report — SolarPulse

**Execution Date:** 2026-12-21  
**Suite:** `frontend/e2e/solarpulse.spec.cjs` (configured via `frontend/playwright.config.cjs`)  
**Environment:**
- Backend: FastAPI (`uvicorn app.main:app --host 127.0.0.1 --port 8103`) connected to PostgreSQL 18.7 (`postgresql+asyncpg://postgres@localhost:5432/solarpulse_audit`)
- Frontend: Vite dev server (`npm run dev -- --host 127.0.0.1 --port 3103`) with `/api` proxy to `127.0.0.1:8103`
- Browser: Headless Chromium (`/usr/bin/chromium`) via Playwright

## Executed Flow & Assertions
1. **Initial Seeded Render (`1280x800`):** Verified `Mojave Array Alpha`, `INV-MJ-01`, `INV-MJ-02`, fleet degradation slope (`/ interval`), and SVG PR chart (`01-desktop-initial.png`).
2. **Inverter History Switch:** Clicked `View History` on `INV-MJ-02` and verified `Telemetry History · INV-MJ-02` loaded live DB points.
3. **Auth Negative & Viewer RBAC:** Submitted invalid password -> verified `role="alert"` displays `Invalid credentials` (`401`). Signed in as `viewer@solarpulse.io` -> verified `viewer` badge and disabled `Submit Telemetry` control.
4. **Engineer Login & Reload Persistence:** Signed in as `engineer@solarpulse.io`, reloaded page, and verified session persisted via `/api/v1/auth/me`.
5. **Telemetry Fault Ingestion & Persistence:** Selected `Inverter Trip` preset, submitted telemetry (`201 Created`), verified `INV-MJ-01` switched to `INVERTER_TRIP` (`fault`), verified ticket `INV-MJ-01: INVERTER_TRIP` created (`02-desktop-fault-ticket.png`), and verified both persisted after full page reload.
6. **Ticket Lifecycle & Filters:** Transitioned ticket `open` -> `acknowledged` -> `resolved` (`PATCH /api/v1/tickets/1`), filtered by `open` (empty state) and `resolved` (ticket visible).
7. **Recovery Telemetry:** Submitted `Normal Sun` preset -> verified `INV-MJ-01` restored to `NONE` (`online`).
8. **Responsive Viewports & Error Monitoring:** Verified zero horizontal overflow (`scrollWidth <= innerWidth`) at `768x1024` (`03-tablet.png`) and `375x812` (`04-mobile.png`), zero HTTP 5xx responses, and zero unexpected browser console errors.

## Observed Result
- **Command:** `NODE_PATH=... playwright test -c playwright.config.cjs`
- **Outcome:** `1 passed (20.5s)` (`exit 0`)
- **Artifacts:** `test-results/01-desktop-initial.png`, `test-results/02-desktop-fault-ticket.png`, `test-results/03-tablet.png`, `test-results/04-mobile.png`
