# Security and Reliability — SolarPulse: Renewable Energy Monitoring (EN03)

**Verification Status:** `REMEDIATED AND VERIFIED`

## 1. Security Controls Implemented
- **Authentication & RBAC:** HS256 JWT tokens include `sub`, `role`, `type="access"`, `iat`, and `exp`; `require_user` validates token claims and DB user existence, and `require_role("engineer", "admin")` restricts `POST /api/v1/telemetry` and `PATCH /api/v1/tickets/{id}` (read-only `viewer` receives HTTP `403`).
- **Password Hashing:** `pwdlib[argon2]` Argon2id hashing for all stored user credentials.
- **CORS & Security Headers:** Explicit origin allowlist (`CORS_ORIGINS`), `allow_credentials=False`, scoped methods/headers, and HTTP response headers (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`).
- **Production Secret Guard:** `Settings.validate_production_secret()` rejects startup in `APP_ENV=production` if `SECRET_KEY` is still the default dev value or `< 32` characters.
- **Input & DB Validation:** Pydantic bounds (`allow_inf_nan=False`, `EmailStr`, `Literal` status transitions) + SQLAlchemy parameterized queries and DB `CHECK` constraints.

## 2. Environment Variables (`.env.example`)
- `APP_ENV`, `SECRET_KEY`, `DATABASE_URL`, `CORS_ORIGINS`, `AUTO_SEED_DEMO`
