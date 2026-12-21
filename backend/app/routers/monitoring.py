from collections import defaultdict
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import asc, desc, select, text
from sqlalchemy.ext.asyncio import AsyncSession
from app.analytics import compute_degradation_trend
from app.core.database import get_db
from app.models import Inverter, InverterTelemetry, MaintenanceTicket, Plant

router = APIRouter(prefix="/api/v1", tags=["monitoring"])


@router.get("/health")
async def health(db: AsyncSession = Depends(get_db)):
    await db.execute(text("SELECT 1"))
    return {"status": "ok", "service": "solarpulse-api", "database": "connected"}


@router.get("/overview")
async def overview(
    ticket_status: str | None = Query(default=None),
    severity: str | None = Query(default=None),
    db: AsyncSession = Depends(get_db),
):
    plant = await db.scalar(select(Plant).order_by(Plant.id).limit(1))
    invs = list((await db.scalars(select(Inverter).order_by(Inverter.serial_number))).all())
    inv_by_id = {inv.id: inv for inv in invs}

    all_telemetry = list(
        (
            await db.scalars(
                select(InverterTelemetry).order_by(asc(InverterTelemetry.recorded_at), asc(InverterTelemetry.id))
            )
        ).all()
    )
    series_by_inv: dict[int, list[InverterTelemetry]] = defaultdict(list)
    fleet_buckets: dict[datetime, list[float]] = defaultdict(list)
    for row in all_telemetry:
        series_by_inv[row.inverter_id].append(row)
        if row.performance_ratio > 0:
            bucket = row.recorded_at.replace(second=0, microsecond=0)
            fleet_buckets[bucket].append(row.performance_ratio)

    fleet_pr_series = [sum(fleet_buckets[ts]) / len(fleet_buckets[ts]) for ts in sorted(fleet_buckets)]
    latest_rows = []
    for inv in invs:
        rows = series_by_inv.get(inv.id, [])
        last = rows[-1] if rows else None
        latest_rows.append({
            "serial_number": inv.serial_number,
            "model": inv.model,
            "rated_kw": inv.rated_kw,
            "status": inv.status,
            "ac_power_kw": last.ac_power_kw if last else 0.0,
            "dc_power_kw": last.dc_power_kw if last else 0.0,
            "irradiance_wm2": last.irradiance_wm2 if last else 0.0,
            "module_temp_c": last.module_temp_c if last else 0.0,
            "performance_ratio": last.performance_ratio if last else 0.0,
            "efficiency_pct": last.efficiency_pct if last else 0.0,
            "fault_code": last.fault_code if last else "NONE",
            "degradation": compute_degradation_trend([r.performance_ratio for r in rows]),
        })

    ticket_q = select(MaintenanceTicket).order_by(desc(MaintenanceTicket.created_at), desc(MaintenanceTicket.id))
    if ticket_status:
        ticket_q = ticket_q.where(MaintenanceTicket.status == ticket_status)
    if severity:
        ticket_q = ticket_q.where(MaintenanceTicket.severity == severity)
    tickets = list((await db.scalars(ticket_q)).all())

    return {
        "plant": {
            "code": plant.code,
            "name": plant.name,
            "region": plant.region,
            "dc_capacity_kw": plant.dc_capacity_kw,
            "tilt_deg": plant.tilt_deg,
        }
        if plant
        else None,
        "inverters": latest_rows,
        "tickets": [
            {
                "id": t.id,
                "inverter_id": t.inverter_id,
                "serial_number": inv_by_id[t.inverter_id].serial_number if t.inverter_id in inv_by_id else "UNKNOWN",
                "title": t.title,
                "severity": t.severity,
                "status": t.status,
                "notes": t.notes,
                "created_at": t.created_at.isoformat(),
                "updated_at": t.updated_at.isoformat(),
            }
            for t in tickets
        ],
        "degradation": compute_degradation_trend(fleet_pr_series),
    }


@router.get("/inverters/{serial_number}/telemetry")
async def inverter_telemetry(
    serial_number: str,
    limit: int = Query(default=24, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
):
    inv = await db.scalar(select(Inverter).where(Inverter.serial_number == serial_number))
    if not inv:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Inverter not found")
    rows = list(
        (
            await db.scalars(
                select(InverterTelemetry)
                .where(InverterTelemetry.inverter_id == inv.id)
                .order_by(desc(InverterTelemetry.recorded_at), desc(InverterTelemetry.id))
                .limit(limit)
            )
        ).all()
    )
    rows.reverse()
    return {
        "serial_number": inv.serial_number,
        "model": inv.model,
        "rated_kw": inv.rated_kw,
        "status": inv.status,
        "degradation": compute_degradation_trend([r.performance_ratio for r in rows]),
        "telemetry": [
            {
                "id": r.id,
                "recorded_at": r.recorded_at.isoformat(),
                "irradiance_wm2": r.irradiance_wm2,
                "dc_power_kw": r.dc_power_kw,
                "ac_power_kw": r.ac_power_kw,
                "module_temp_c": r.module_temp_c,
                "efficiency_pct": r.efficiency_pct,
                "performance_ratio": r.performance_ratio,
                "fault_code": r.fault_code,
            }
            for r in rows
        ],
    }
