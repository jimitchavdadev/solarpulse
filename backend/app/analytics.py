"""Solar performance ratio (PR), inverter efficiency, and scikit-learn degradation trend."""

import numpy as np
from sklearn.linear_model import LinearRegression


def compute_pr_and_efficiency(
    irradiance_wm2: float,
    dc_power_kw: float,
    ac_power_kw: float,
    rated_kw: float,
) -> tuple[float, float]:
    eff = round((ac_power_kw / max(0.1, dc_power_kw)) * 100.0, 2) if dc_power_kw > 0 else 0.0
    expected_kw = rated_kw * (irradiance_wm2 / 1000.0)
    pr = round(min(1.15, ac_power_kw / max(0.1, expected_kw)), 3) if irradiance_wm2 > 10 else 0.0
    return eff, pr


def detect_fault(irradiance_wm2: float, ac_power_kw: float, module_temp_c: float, pr: float) -> str:
    if irradiance_wm2 > 300 and ac_power_kw <= 0.5:
        return "INVERTER_TRIP"
    if module_temp_c >= 75.0:
        return "THERMAL_DERATING"
    if irradiance_wm2 > 250 and pr < 0.65:
        return "LOW_PR_SOILING"
    return "NONE"


def compute_degradation_trend(pr_series: list[float]) -> dict[str, float | str]:
    if len(pr_series) < 3:
        return {"slope_per_interval": 0.0, "status": "insufficient_data"}
    x = np.arange(len(pr_series)).reshape(-1, 1)
    y = np.array(pr_series, dtype=float)
    reg = LinearRegression().fit(x, y)
    slope = round(float(reg.coef_[0]), 5)
    status = "degrading" if slope < -0.005 else "stable"
    return {"slope_per_interval": slope, "status": status}
