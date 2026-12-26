from prometheus_client import CONTENT_TYPE_LATEST, Counter, generate_latest
from fastapi import APIRouter, Response

router = APIRouter(tags=["metrics"])

TELEMETRY_INGESTED = Counter(
    "solarpulse_telemetry_ingested_total",
    "Total inverter telemetry payloads ingested",
    ["serial_number", "fault_code"],
)

FAULTS_DETECTED = Counter(
    "solarpulse_faults_detected_total",
    "Total inverter fault events detected",
    ["fault_code"],
)


@router.get("/metrics")
async def prometheus_metrics() -> Response:
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)
