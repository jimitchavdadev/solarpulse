# Business Logic and Workflows — SolarPulse: Renewable Energy Monitoring (EN03)

**Verification Status:** `REMEDIATED AND VERIFIED`

## 1. Core Domain Workflows
1. **Performance Ratio & Efficiency:** AC/DC conversion efficiency is `min(100, (ac_kw / dc_kw) * 100)` when `dc_kw > 0`; IEC 61724 PR is `min(1.15, ac_kw / max(0.1, rated_kw * (irradiance / 1000)))` when `irradiance > 10` (else `0.0`).
2. **Fault Classification & Inverter Status:**
   - `irradiance > 300` and `ac_kw <= 0.5` -> `INVERTER_TRIP` (`status="fault"`, `severity="critical"`)
   - `module_temp_c >= 75.0` -> `THERMAL_DERATING` (`status="derated"`, `severity="high"`)
   - `irradiance > 250` and `pr < 0.65` -> `LOW_PR_SOILING` (`status="derated"`, `severity="medium"`)
   - Otherwise -> `NONE` (`status="online"`)
3. **Ticket Deduplication & Lifecycle:** Active (`open` or `acknowledged`) tickets for the same `(inverter_id, title)` are updated in place rather than duplicated; engineers transition tickets across `open` -> `acknowledged` -> `resolved` via `PATCH /api/v1/tickets/{id}`.
4. **Degradation Trend:** `scikit-learn` `LinearRegression` fits chronological daytime (`pr > 0`) samples per inverter and fleet-wide hourly averages (`insufficient_data` if `< 3` samples, `degrading` if slope `< -0.005`, else `stable`).

```mermaid
sequenceDiagram
    participant U as Engineer
    participant FE as Vue 3 UI
    participant API as FastAPI
    participant DB as PostgreSQL/SQLite
    U->>FE: Submit telemetry / preset
    FE->>API: POST /api/v1/telemetry (JWT)
    API->>API: Verify engineer role + compute PR, Eff, Fault
    API->>DB: Insert telemetry, update inverter status, upsert open ticket
    DB-->>API: Committed rows
    API-->>FE: 201 Created JSON
    FE->>API: Refresh overview & inverter history
```
