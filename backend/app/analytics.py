"""Solar performance ratio (PR), inverter efficiency, fault rules, and degradation trends."""

import numpy as np
from sklearn.linear_model import LinearRegression


def compute_pr_and_efficiency(
    irradiance_wm2: float,
    dc_power_kw: float,
    ac_power_kw: float,
    rated_kw: float,
) -> tuple[float, float]:
    """Compute AC/DC conversion efficiency (%) and IEC 61724 performance ratio."""
    eff = round(min(100.0, (ac_power_kw / dc_power_kw) * 100.0), 2) if dc_power_kw > 0 else 0.0
    expected_kw = rated_kw * (irradiance_wm2 / 1000.0)
    pr = round(min(1.15, ac_power_kw / max(0.1, expected_kw)), 3) if irradiance_wm2 > 10 else 0.0
    return eff, pr


def detect_fault(irradiance_wm2: float, ac_power_kw: float, module_temp_c: float, pr: float) -> str:
    """Classify inverter fault state from irradiance, AC output, module temperature, and PR."""
    if irradiance_wm2 > 300 and ac_power_kw <= 0.5:
        return "INVERTER_TRIP"
    if module_temp_c >= 75.0:
        return "THERMAL_DERATING"
    if irradiance_wm2 > 250 and pr < 0.65:
        return "LOW_PR_SOILING"
    return "NONE"


def fault_to_status_and_severity(fault_code: str) -> tuple[str, str]:
    """Map fault code to (inverter_status, ticket_severity)."""
    mapping = {
        "INVERTER_TRIP": ("fault", "critical"),
        "THERMAL_DERATING": ("derated", "high"),
        "LOW_PR_SOILING": ("derated", "medium"),
    }
    return mapping.get(fault_code, ("online", "none"))


def compute_degradation_trend(pr_series: list[float]) -> dict[str, float | str | int]:
    """Fit a linear regression over active daytime PR samples to estimate degradation slope."""
    valid = [float(v) for v in pr_series if v > 0]
    if len(valid) < 3:
        return {"slope_per_interval": 0.0, "status": "insufficient_data", "sample_count": len(valid)}
    x = np.arange(len(valid)).reshape(-1, 1)
    y = np.array(valid, dtype=float)
    reg = LinearRegression().fit(x, y)
    slope = round(float(reg.coef_[0]), 5)
    status = "degrading" if slope < -0.005 else "stable"
    return {"slope_per_interval": slope, "status": status, "sample_count": len(valid)}
