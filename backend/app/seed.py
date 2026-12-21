from datetime import UTC, datetime, timedelta
from math import sin
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.analytics import compute_pr_and_efficiency
from app.core.security import hash_password
from app.models import Inverter, InverterTelemetry, Plant, User


async def seed_demo(db: AsyncSession) -> None:
    if (await db.scalar(select(func.count(User.id))) or 0) == 0:
        db.add_all([
            User(
                email="engineer@solarpulse.io",
                full_name="Solar Plant Engineer",
                hashed_password=hash_password("SolarPass123!"),
                role="engineer",
            ),
            User(
                email="viewer@solarpulse.io",
                full_name="Operations Viewer",
                hashed_password=hash_password("ViewerPass123!"),
                role="viewer",
            ),
        ])
    if (await db.scalar(select(func.count(Plant.id))) or 0) == 0:
        plant = Plant(
            code="SP-MOJAVE-01",
            name="Mojave Array Alpha",
            region="Southwest",
            dc_capacity_kw=5000.0,
            tilt_deg=28.0,
        )
        db.add(plant)
        await db.flush()
        inv1 = Inverter(plant_id=plant.id, serial_number="INV-MJ-01", model="SunPower-2500", rated_kw=2500.0)
        inv2 = Inverter(plant_id=plant.id, serial_number="INV-MJ-02", model="SunPower-2500", rated_kw=2500.0)
        db.add_all([inv1, inv2])
        await db.flush()
        now = datetime.now(UTC).replace(minute=0, second=0, microsecond=0)
        for h in range(12, -1, -1):
            irr = round(250.0 + 650.0 * max(0.0, sin((12 - h) / 3.8)), 1)
            for inv in (inv1, inv2):
                dc = round(inv.rated_kw * (irr / 1000.0) * 0.92, 1)
                ac = round(dc * 0.96, 1)
                eff, pr = compute_pr_and_efficiency(irr, dc, ac, inv.rated_kw)
                db.add(
                    InverterTelemetry(
                        inverter_id=inv.id,
                        recorded_at=now - timedelta(hours=h),
                        irradiance_wm2=irr,
                        dc_power_kw=dc,
                        ac_power_kw=ac,
                        module_temp_c=42.0,
                        efficiency_pct=eff,
                        performance_ratio=pr,
                        fault_code="NONE",
                    )
                )
    await db.commit()
