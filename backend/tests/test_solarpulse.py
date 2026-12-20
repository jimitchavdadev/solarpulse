import pytest
from httpx import ASGITransport, AsyncClient
from app.main import app


@pytest.mark.asyncio
async def test_solarpulse_overview_login_and_fault_ticket():
    async with app.router.lifespan_context(app):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
            h = await c.get("/api/v1/health")
            assert h.status_code == 200

            ov = await c.get("/api/v1/overview")
            assert ov.status_code == 200
            assert len(ov.json()["inverters"]) == 2

            login = await c.post("/api/v1/auth/login", json={"email": "engineer@solarpulse.io", "password": "SolarPass123!"})
            assert login.status_code == 200
            token = login.json()["access_token"]

            fault = await c.post(
                "/api/v1/telemetry",
                headers={"Authorization": f"Bearer {token}"},
                json={"serial_number": "INV-MJ-01", "irradiance_wm2": 850, "dc_power_kw": 1200, "ac_power_kw": 0.0, "module_temp_c": 48},
            )
            assert fault.status_code == 201
            assert fault.json()["fault_code"] == "INVERTER_TRIP"
