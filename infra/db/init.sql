CREATE EXTENSION IF NOT EXISTS timescaledb;

CREATE TABLE IF NOT EXISTS plants (
    id BIGSERIAL PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    region TEXT NOT NULL,
    dc_capacity_kw DOUBLE PRECISION NOT NULL,
    tilt_deg DOUBLE PRECISION NOT NULL DEFAULT 28.0,
    commissioned_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS inverters (
    id BIGSERIAL PRIMARY KEY,
    plant_id BIGINT NOT NULL REFERENCES plants(id) ON DELETE CASCADE,
    serial_number TEXT NOT NULL UNIQUE,
    model TEXT NOT NULL,
    rated_kw DOUBLE PRECISION NOT NULL,
    status TEXT NOT NULL DEFAULT 'online'
);

CREATE TABLE IF NOT EXISTS inverter_telemetry (
    id BIGSERIAL,
    inverter_id BIGINT NOT NULL REFERENCES inverters(id) ON DELETE CASCADE,
    recorded_at TIMESTAMPTZ NOT NULL,
    irradiance_wm2 DOUBLE PRECISION NOT NULL,
    dc_power_kw DOUBLE PRECISION NOT NULL,
    ac_power_kw DOUBLE PRECISION NOT NULL,
    module_temp_c DOUBLE PRECISION NOT NULL,
    efficiency_pct DOUBLE PRECISION NOT NULL,
    performance_ratio DOUBLE PRECISION NOT NULL,
    fault_code TEXT NOT NULL DEFAULT 'NONE',
    PRIMARY KEY (id, recorded_at)
);

SELECT create_hypertable('inverter_telemetry', 'recorded_at', if_not_exists => TRUE);
SELECT set_chunk_time_interval('inverter_telemetry', INTERVAL '1 day');
ALTER TABLE inverter_telemetry SET (
    timescaledb.compress,
    timescaledb.compress_segmentby = 'inverter_id',
    timescaledb.compress_orderby = 'recorded_at DESC'
);
SELECT add_compression_policy('inverter_telemetry', INTERVAL '7 days', if_not_exists => TRUE);
