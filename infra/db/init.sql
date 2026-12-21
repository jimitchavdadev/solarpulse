CREATE EXTENSION IF NOT EXISTS timescaledb;

CREATE TABLE IF NOT EXISTS users (
    id BIGSERIAL PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    full_name VARCHAR(120) NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    role VARCHAR(32) NOT NULL DEFAULT 'engineer'
);

CREATE TABLE IF NOT EXISTS plants (
    id BIGSERIAL PRIMARY KEY,
    code VARCHAR(40) NOT NULL UNIQUE,
    name VARCHAR(120) NOT NULL,
    region VARCHAR(80) NOT NULL,
    dc_capacity_kw DOUBLE PRECISION NOT NULL CHECK (dc_capacity_kw > 0),
    tilt_deg DOUBLE PRECISION NOT NULL DEFAULT 28.0,
    commissioned_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS inverters (
    id BIGSERIAL PRIMARY KEY,
    plant_id BIGINT NOT NULL REFERENCES plants(id) ON DELETE CASCADE,
    serial_number VARCHAR(60) NOT NULL UNIQUE,
    model VARCHAR(80) NOT NULL,
    rated_kw DOUBLE PRECISION NOT NULL CHECK (rated_kw > 0),
    status VARCHAR(32) NOT NULL DEFAULT 'online'
);

CREATE TABLE IF NOT EXISTS inverter_telemetry (
    id BIGSERIAL,
    inverter_id BIGINT NOT NULL REFERENCES inverters(id) ON DELETE CASCADE,
    recorded_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    irradiance_wm2 DOUBLE PRECISION NOT NULL CHECK (irradiance_wm2 >= 0),
    dc_power_kw DOUBLE PRECISION NOT NULL CHECK (dc_power_kw >= 0),
    ac_power_kw DOUBLE PRECISION NOT NULL CHECK (ac_power_kw >= 0),
    module_temp_c DOUBLE PRECISION NOT NULL,
    efficiency_pct DOUBLE PRECISION NOT NULL,
    performance_ratio DOUBLE PRECISION NOT NULL,
    fault_code VARCHAR(40) NOT NULL DEFAULT 'NONE',
    PRIMARY KEY (id, recorded_at)
);

CREATE TABLE IF NOT EXISTS maintenance_tickets (
    id BIGSERIAL PRIMARY KEY,
    inverter_id BIGINT NOT NULL REFERENCES inverters(id) ON DELETE CASCADE,
    title VARCHAR(160) NOT NULL,
    severity VARCHAR(24) NOT NULL DEFAULT 'high',
    status VARCHAR(24) NOT NULL DEFAULT 'open',
    notes TEXT NOT NULL DEFAULT '',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS ix_telemetry_inv_recorded ON inverter_telemetry (inverter_id, recorded_at DESC);
CREATE INDEX IF NOT EXISTS ix_tickets_inv_status ON maintenance_tickets (inverter_id, status);

SELECT create_hypertable('inverter_telemetry', 'recorded_at', if_not_exists => TRUE);
SELECT set_chunk_time_interval('inverter_telemetry', INTERVAL '1 day');
ALTER TABLE inverter_telemetry SET (
    timescaledb.compress,
    timescaledb.compress_segmentby = 'inverter_id',
    timescaledb.compress_orderby = 'recorded_at DESC'
);
SELECT add_compression_policy('inverter_telemetry', INTERVAL '7 days', if_not_exists => TRUE);
