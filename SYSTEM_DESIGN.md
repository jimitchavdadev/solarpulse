# SolarPulse — System Design
Ingests inverter telemetry, computes AC/DC efficiency and IEC 61724 Performance Ratio, detects `INVERTER_TRIP` / `THERMAL_DERATING` / `LOW_PR_SOILING`, opens maintenance tickets, and fits linear degradation slopes via `scikit-learn`.
