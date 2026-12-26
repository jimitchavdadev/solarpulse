from datetime import UTC, datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.analytics import compute_pr_and_efficiency, detect_fault, fault_to_status_and_severity
from app.core.database import get_db
from app.core.security import require_role
from app.metrics import FAULTS_DETECTED, TELEMETRY_INGESTED
from app.models import Inverter, InverterTelemetry, MaintenanceTicket, User
from app.schemas import TelemetryReq, TicketUpdateReq

router = APIRouter(prefix="/api/v1", tags=["operations"])


@router.post("/telemetry", status_code=status.HTTP_201_CREATED)
async def ingest(
    req: TelemetryReq,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_role("engineer", "admin")),
):
    inv = await db.scalar(select(Inverter).where(Inverter.serial_number == req.serial_number))
    if not inv:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Inverter not found")
    eff, pr = compute_pr_and_efficiency(req.irradiance_wm2, req.dc_power_kw, req.ac_power_kw, inv.rated_kw)
    fault = detect_fault(req.irradiance_wm2, req.ac_power_kw, req.module_temp_c, pr)
    inv_status, severity = fault_to_status_and_severity(fault)
    inv.status = inv_status

    row = InverterTelemetry(
        inverter_id=inv.id,
        irradiance_wm2=req.irradiance_wm2,
        dc_power_kw=req.dc_power_kw,
        ac_power_kw=req.ac_power_kw,
        module_temp_c=req.module_temp_c,
        efficiency_pct=eff,
        performance_ratio=pr,
        fault_code=fault,
    )
    db.add(row)
    TELEMETRY_INGESTED.labels(serial_number=inv.serial_number, fault_code=fault).inc()

    if fault != "NONE":
        FAULTS_DETECTED.labels(fault_code=fault).inc()
        title = f"{inv.serial_number}: {fault}"
        existing = await db.scalar(
            select(MaintenanceTicket).where(
                MaintenanceTicket.inverter_id == inv.id,
                MaintenanceTicket.title == title,
                MaintenanceTicket.status.in_(["open", "acknowledged"]),
            )
        )
        note_text = f"PR={pr}, Eff={eff}%, Temp={req.module_temp_c}C, Irr={req.irradiance_wm2}W/m2"
        if existing:
            existing.notes = note_text
            existing.updated_at = datetime.now(UTC)
        else:
            db.add(
                MaintenanceTicket(
                    inverter_id=inv.id,
                    title=title,
                    severity=severity,
                    notes=note_text,
                )
            )
    await db.commit()
    return {
        "serial_number": inv.serial_number,
        "status": inv.status,
        "efficiency_pct": eff,
        "performance_ratio": pr,
        "fault_code": fault,
    }


@router.patch("/tickets/{ticket_id}")
async def update_ticket(
    ticket_id: int,
    req: TicketUpdateReq,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_role("engineer", "admin")),
):
    ticket = await db.scalar(select(MaintenanceTicket).where(MaintenanceTicket.id == ticket_id))
    if not ticket:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ticket not found")
    ticket.status = req.status
    if req.notes is not None:
        ticket.notes = req.notes
    ticket.updated_at = datetime.now(UTC)
    await db.commit()
    await db.refresh(ticket)
    return {
        "id": ticket.id,
        "inverter_id": ticket.inverter_id,
        "title": ticket.title,
        "severity": ticket.severity,
        "status": ticket.status,
        "notes": ticket.notes,
        "updated_at": ticket.updated_at.isoformat(),
    }
