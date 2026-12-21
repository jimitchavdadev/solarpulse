# Security Audit — SolarPulse

**Audit Scope:** Full-stack source review and dynamic verification of `backend/`, `frontend/`, and `infra/` on `audit/remediation`.  
**Threat Model Assumed:** Internet-facing or intranet web dashboard with unauthenticated read visibility on overview/history (or operator login) and authenticated `engineer`/`admin` write operations over HTTP/JSON.

## Findings & Remediations
1. **Wildcard CORS Policy (P0 — Remediated):**
   - *Baseline:* `app/main.py:56` configured `allow_origins=["*"]`, `allow_methods=["*"]`, `allow_headers=["*"]`.
   - *Fix:* `Settings.cors_origins` defaults to `http://localhost:3103,http://127.0.0.1:3103`, `allow_credentials=False`, methods restricted to `GET, POST, PATCH, OPTIONS`, headers restricted to `Authorization, Content-Type`.
2. **Default JWT Secret in Production (P0 — Remediated):**
   - *Baseline:* `Settings.secret_key` accepted the hardcoded dev secret even when `APP_ENV=production`.
   - *Fix:* Added `Settings.validate_production_secret()` (`model_validator`) raising `ValueError` in `production` if `secret_key` matches `DEFAULT_DEV_SECRET` or has length `< 32` (covered by `test_production_secret_validation`).
3. **Missing Role-Based Access Control (P0 — Remediated):**
   - *Baseline:* `POST /api/v1/telemetry` checked only JWT signature (`require_user`) without verifying user existence or role.
   - *Fix:* Added `require_user` DB lookup + `require_role("engineer", "admin")` guard returning `403 Forbidden` for `viewer` accounts (verified in `test_auth_rbac_validation_and_error_paths` and Playwright E2E).
4. **JWT Claims & Error Handling (P1 — Remediated):**
   - *Baseline:* `decode_token` caught broad `Exception` and tokens lacked `type`/`iat`.
   - *Fix:* Tokens include `type="access"` and `iat`; `decode_token` catches `jwt.PyJWTError` and verifies claim integrity.
5. **Input Validation & Security Headers (P1 — Remediated):**
   - Added `EmailStr`, `allow_inf_nan=False`, numeric bounds in `schemas.py`, SQL `CHECK` constraints in `models.py`/`init.sql`, and HTTP headers (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`).

## Residual Risks / Notes
- `overview` and `inverters/{serial}/telemetry` remain intentionally readable without authentication for plant display boards; if private tenant isolation is needed later, add `Depends(require_user)` to read routes.
- TLS termination and rate limiting are expected at an upstream reverse proxy / API gateway in production.
