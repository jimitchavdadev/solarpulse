import pytest
from httpx import ASGITransport, AsyncClient
from app.analytics import compute_degradation_trend, compute_pr_and_efficiency, detect_fault
from app.core.config import Settings, get_settings
from app.core.database import reset_engine
from app.main import app


@pytest.fixture
async def client(tmp_path, monkeypatch):
    db_file = tmp_path / "test_solarpulse.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite+aiosqlite:///{db_file}")
    monkeypatch.setenv("AUTO_SEED_DEMO", "true")
    get_settings.cache_clear()
    await reset_engine()
    async with app.router.lifespan_context(app):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
            yield ac
    await reset_engine()
    get_settings.cache_clear()


def test_analytics_pr_efficiency_fault_and_degradation():
    eff, pr = compute_pr_and_efficiency(1000.0, 2200.0, 2100.0, 2500.0)
    assert eff == 95.45
    assert pr == 0.84
    assert compute_pr_and_efficiency(5.0, 0.0, 0.0, 2500.0) == (0.0, 0.0)

    assert detect_fault(850.0, 0.0, 48.0, 0.0) == "INVERTER_TRIP"
    assert detect_fault(700.0, 1500.0, 78.0, 0.82) == "THERMAL_DERATING"
    assert detect_fault(600.0, 900.0, 45.0, 0.60) == "LOW_PR_SOILING"
    assert detect_fault(800.0, 1800.0, 45.0, 0.90) == "NONE"

    assert compute_degradation_trend([0.88, 0.87])["status"] == "insufficient_data"
    deg = compute_degradation_trend([0.90, 0.88, 0.86, 0.84, 0.82])
    assert deg["status"] == "degrading"
    assert deg["slope_per_interval"] < -0.005


def test_production_secret_validation():
    with pytest.raises(ValueError, match="SECRET_KEY"):
        Settings(app_env="production")


@pytest.mark.asyncio
async def test_health_overview_and_telemetry_history(client: AsyncClient):
    h = await client.get("/api/v1/health")
    assert h.status_code == 200
    assert h.json()["database"] == "connected"

    ov = await client.get("/api/v1/overview")
    assert ov.status_code == 200
    data = ov.json()
    assert data["plant"]["code"] == "SP-MOJAVE-01"
    assert len(data["inverters"]) == 2
    assert data["degradation"]["status"] == "stable"
    assert data["degradation"]["sample_count"] == 13

    hist = await client.get("/api/v1/inverters/INV-MJ-01/telemetry?limit=10")
    assert hist.status_code == 200
    assert len(hist.json()["telemetry"]) == 10

    assert (await client.get("/api/v1/inverters/NO-SUCH-INV/telemetry")).status_code == 404


@pytest.mark.asyncio
async def test_auth_rbac_validation_and_error_paths(client: AsyncClient):
    bad_login = await client.post("/api/v1/auth/login", json={"email": "engineer@solarpulse.io", "password": "wrong"})
    assert bad_login.status_code == 401
    assert (await client.get("/api/v1/auth/me", headers={"Authorization": "Bearer invalid.jwt.token"})).status_code == 401
    assert (await client.post("/api/v1/telemetry", json={"serial_number": "INV-MJ-01", "irradiance_wm2": 850, "dc_power_kw": 1200, "ac_power_kw": 0, "module_temp_c": 48})).status_code == 401

    v_login = await client.post("/api/v1/auth/login", json={"email": "viewer@solarpulse.io", "password": "ViewerPass123!"})
    v_token = v_login.json()["access_token"]
    assert (await client.post("/api/v1/telemetry", headers={"Authorization": f"Bearer {v_token}"}, json={"serial_number": "INV-MJ-01", "irradiance_wm2": 850, "dc_power_kw": 1200, "ac_power_kw": 0, "module_temp_c": 48})).status_code == 403

    e_login = await client.post("/api/v1/auth/login", json={"email": "engineer@solarpulse.io", "password": "SolarPass123!"})
    token = e_login.json()["access_token"]
    assert (await client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})).json()["role"] == "engineer"
    assert (await client.post("/api/v1/telemetry", headers={"Authorization": f"Bearer {token}"}, json={"serial_number": "UNKNOWN", "irradiance_wm2": 800, "dc_power_kw": 100, "ac_power_kw": 90, "module_temp_c": 40})).status_code == 404
    assert (await client.post("/api/v1/telemetry", headers={"Authorization": f"Bearer {token}"}, json={"serial_number": "INV-MJ-01", "irradiance_wm2": 9999, "dc_power_kw": 100, "ac_power_kw": 90, "module_temp_c": 40})).status_code == 422
    assert (await client.patch("/api/v1/tickets/9999", headers={"Authorization": f"Bearer {token}"}, json={"status": "resolved"})).status_code == 404


@pytest.mark.asyncio
async def test_fault_dedup_ticket_lifecycle_and_filters(client: AsyncClient):
    e_login = await client.post("/api/v1/auth/login", json={"email": "engineer@solarpulse.io", "password": "SolarPass123!"})
    token = e_login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    for _ in range(2):
        trip = await client.post("/api/v1/telemetry", headers=headers, json={"serial_number": "INV-MJ-01", "irradiance_wm2": 850, "dc_power_kw": 1200, "ac_power_kw": 0, "module_temp_c": 48})
        assert trip.status_code == 201 and trip.json()["fault_code"] == "INVERTER_TRIP"

    thermal = await client.post("/api/v1/telemetry", headers=headers, json={"serial_number": "INV-MJ-02", "irradiance_wm2": 900, "dc_power_kw": 1700, "ac_power_kw": 1600, "module_temp_c": 78})
    assert thermal.status_code == 201 and thermal.json()["fault_code"] == "THERMAL_DERATING"

    crit_open = (await client.get("/api/v1/overview?ticket_status=open&severity=critical")).json()["tickets"]
    assert len(crit_open) == 1
    tid = crit_open[0]["id"]

    ack = await client.patch(f"/api/v1/tickets/{tid}", headers=headers, json={"status": "acknowledged", "notes": "Dispatching tech"})
    assert ack.status_code == 200 and ack.json()["status"] == "acknowledged"
    res = await client.patch(f"/api/v1/tickets/{tid}", headers=headers, json={"status": "resolved", "notes": "Breaker reset"})
    assert res.status_code == 200 and res.json()["status"] == "resolved"

    rec = await client.post("/api/v1/telemetry", headers=headers, json={"serial_number": "INV-MJ-01", "irradiance_wm2": 850, "dc_power_kw": 1950, "ac_power_kw": 1870, "module_temp_c": 44})
    assert rec.status_code == 201 and rec.json()["status"] == "online"

    metrics = await client.get("/metrics")
    assert metrics.status_code == 200 and "solarpulse_telemetry_ingested_total" in metrics.text
