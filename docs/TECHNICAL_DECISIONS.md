# Technical Decisions — SolarPulse: Renewable Energy Monitoring (EN03)

**Verification Status:** `IMPLEMENTED AND VERIFIED`

## Recorded Architectural & Implementation Decisions
# Architectural Decisions
- **ADR-001**: Vue 3 `<script setup lang="ts">` + Composition API for reactive inverter KPIs.
- **ADR-002**: `scikit-learn` LinearRegression for deterministic PR degradation slope estimation.

- Local Docker networking uses `docker-compose.host.yml` alongside `docker-compose.yml` on hosts where bridge `veth` creation is restricted.
