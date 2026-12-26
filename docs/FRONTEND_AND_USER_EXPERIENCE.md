# Frontend and User Experience — SolarPulse: Renewable Energy Monitoring (EN03)

**Verification Status:** `REMEDIATED AND VERIFIED`

## 1. Frontend Stack
- Vue 3 (`<script setup lang="ts">`) + TypeScript (`strict`, `noEmit: true`) + Vite 6 + Vitest 3

## 2. Architecture & Screens
- `frontend/src/App.vue` — Root coordinator managing persisted JWT session (`localStorage` + `/auth/me`), overview state, telemetry history, and banners.
- `frontend/src/components/AppHeader.vue` — Top navigation bar with plant badge, refresh, user role pill, and Sign In / Sign Out controls.
- `frontend/src/components/LoginModal.vue` — Accessible dialog (`role="dialog"`, `aria-modal="true"`) with email/password inputs, demo fill helpers, and `role="alert"` error feedback.
- `frontend/src/components/PlantSummary.vue` — Plant metadata, fleet AC kW, average PR, open ticket count, and `scikit-learn` fleet degradation trend.
- `frontend/src/components/InverterGrid.vue` — Responsive inverter cards with status/fault badges, PR/efficiency/irradiance/temp KPIs, per-inverter slope, and history selection.
- `frontend/src/components/TelemetryHistory.vue` — SVG PR trend sparkline and chronological telemetry table.
- `frontend/src/components/TelemetryForm.vue` — Role-gated telemetry submission form with domain presets and numeric validation.
- `frontend/src/components/TicketPanel.vue` — Filterable maintenance ticket table (`status` / `severity`) with engineer lifecycle actions (`Acknowledge`, `Resolve`, `Reopen`).

## 3. Accessibility & Responsiveness
- Semantic landmarks, skip-to-content link, `:focus-visible` outlines, WCAG AA color contrast, `prefers-reduced-motion` support, and verified zero horizontal overflow at `1280x800`, `768x1024`, and `375x812`.
