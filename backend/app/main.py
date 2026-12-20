from contextlib import asynccontextmanager
from datetime import UTC, datetime, timedelta
from math import sin
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field
from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.analytics import compute_degradation_trend, compute_pr_and_efficiency, detect_fault
from app.core.config import get_settings
from app.core.database import Base, get_db, get_engine, get_session_factory
from app.core.security import create_token, decode_token, hash_password, verify_password
from app.models import Inverter, InverterTelemetry, MaintenanceTicket, Plant, User

bearer = HTTPBearer(auto_error=False)


async def seed_demo(db: AsyncSession) -> None:
    if (await db.scalar(select(func.count(User.id))) or 0) == 0:
        db.add(User(email="engineer@solarpulse.io", full_name="Solar Plant Engineer", hashed_password=hash_password("SolarPass123!"), role="engineer"))
    if (await db.scalar(select(func.count(Plant.id))) or 0) == 0:
        p = Plant(code="SP-MOJAVE-01", name="Mojave Array Alpha", region="Southwest", dc_capacity_kw=5000.0)
        db.add(p)
        await db.flush()
        inv1 = Inverter(plant_id=p.id, serial_number="INV-MJ-01", model="SunPower-2500", rated_kw=2500.0)
        inv2 = Inverter(plant_id=p.id, serial_number="INV-MJ-02", model="SunPower-2500", rated_kw=2500.0)
        db.add_all([inv1, inv2])
        await db.flush()
        now = datetime.now(UTC).replace(minute=0, second=0, microsecond=0)
        for h in range(12, -1, -1):
            irr = round(250.0 + 650.0 * max(0.0, sin((12 - h) / 3.8)), 1)
            for inv in (inv1, inv2):
                dc = round(inv.rated_kw * (irr / 1000.0) * 0.92, 1)
                ac = round(dc * 0.96, 1)
                eff, pr = compute_pr_and_efficiency(irr, dc, ac, inv.rated_kw)
                db.add(InverterTelemetry(
                    inverter_id=inv.id, recorded_at=now - timedelta(hours=h),
                    irradiance_wm2=irr, dc_power_kw=dc, ac_power_kw=ac,
                    module_temp_c=42.0, efficiency_pct=eff, performance_ratio=pr, fault_code="NONE",
                ))
    await db.commit()


@asynccontextmanager
async def lifespan(_: FastAPI):
    async with get_engine().begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    if get_settings().auto_seed_demo:
        async with get_session_factory()() as session:
            await seed_demo(session)
    yield


app = FastAPI(title="SolarPulse API", version="1.0.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


async def require_user(creds: HTTPAuthorizationCredentials | None = Depends(bearer)) -> dict:
    if creds is None:
        raise HTTPException(status_code=401, detail="Missing token")
    try:
        return decode_token(creds.credentials)
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")


class LoginReq(BaseModel):
    email: str
    password: str


class TelemetryReq(BaseModel):
    serial_number: str
    irradiance_wm2: float = Field(ge=0, le=1500)
    dc_power_kw: float = Field(ge=0)
    ac_power_kw: float = Field(ge=0)
    module_temp_c: float = Field(ge=-20, le=110)


@app.get("/api/v1/health")
async def health():
    return {"status": "ok", "service": "solarpulse-api"}


@app.post("/api/v1/auth/login")
async def login(req: LoginReq, db: AsyncSession = Depends(get_db)):
    u = await db.scalar(select(User).where(User.email == req.email))
    if not u or not verify_password(req.password, u.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return {"access_token": create_token(u.email, u.role), "full_name": u.full_name, "role": u.role}


@app.get("/api/v1/overview")
async def overview(db: AsyncSession = Depends(get_db)):
    invs = list((await db.scalars(select(Inverter))).all())
    tickets = list((await db.scalars(select(MaintenanceTicket).order_by(desc(MaintenanceTicket.created_at)))).all())
    latest_rows = []
    pr_list = []
    for inv in invs:
        last = await db.scalar(select(InverterTelemetry).where(InverterTelemetry.inverter_id == inv.id).order_by(desc(InverterTelemetry.recorded_at)).limit(1))
        if last:
            pr_list.append(last.performance_ratio)
        latest_rows.append({
            "serial_number": inv.serial_number, "model": inv.model, "rated_kw": inv.rated_kw,
            "ac_power_kw": last.ac_power_kw if last else 0, "performance_ratio": last.performance_ratio if last else 0,
            "efficiency_pct": last.efficiency_pct if last else 0, "fault_code": last.fault_code if last else "NONE",
        })
    return {"inverters": latest_rows, "tickets": [{"id": t.id, "title": t.title, "severity": t.severity, "status": t.status} for t in tickets], "degradation": compute_degradation_trend(pr_list)}


@app.post("/api/v1/telemetry", status_code=status.HTTP_201_CREATED)
async def ingest(req: TelemetryReq, db: AsyncSession = Depends(get_db), _: dict = Depends(require_user)):
    inv = await db.scalar(select(Inverter).where(Inverter.serial_number == req.serial_number))
    if not inv:
        raise HTTPException(status_code=404, detail="Inverter not found")
    eff, pr = compute_pr_and_efficiency(req.irradiance_wm2, req.dc_power_kw, req.ac_power_kw, inv.rated_kw)
    fault = detect_fault(req.irradiance_wm2, req.ac_power_kw, req.module_temp_c, pr)
    row = InverterTelemetry(
        inverter_id=inv.id, irradiance_wm2=req.irradiance_wm2, dc_power_kw=req.dc_power_kw,
        ac_power_kw=req.ac_power_kw, module_temp_c=req.module_temp_c, efficiency_pct=eff,
        performance_ratio=pr, fault_code=fault,
    )
    db.add(row)
    if fault != "NONE":
        db.add(MaintenanceTicket(inverter_id=inv.id, title=f"{inv.serial_number}: {fault}", severity="high", notes=f"PR={pr}, Temp={req.module_temp_c}C"))
    await db.commit()
    return {"serial_number": inv.serial_number, "efficiency_pct": eff, "performance_ratio": pr, "fault_code": fault}
