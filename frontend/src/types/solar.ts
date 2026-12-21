export interface DegradationTrend {
  slope_per_interval: number;
  status: "insufficient_data" | "degrading" | "stable" | string;
  sample_count: number;
}

export interface PlantSummaryData {
  code: string;
  name: string;
  region: string;
  dc_capacity_kw: number;
  tilt_deg: number;
}

export interface InverterRow {
  serial_number: string;
  model: string;
  rated_kw: number;
  status: string;
  ac_power_kw: number;
  dc_power_kw: number;
  irradiance_wm2: number;
  module_temp_c: number;
  performance_ratio: number;
  efficiency_pct: number;
  fault_code: string;
  degradation: DegradationTrend;
}

export interface TelemetryPoint {
  id: number;
  recorded_at: string;
  irradiance_wm2: number;
  dc_power_kw: number;
  ac_power_kw: number;
  module_temp_c: number;
  efficiency_pct: number;
  performance_ratio: number;
  fault_code: string;
}

export interface InverterHistory {
  serial_number: string;
  model: string;
  rated_kw: number;
  status: string;
  degradation: DegradationTrend;
  telemetry: TelemetryPoint[];
}

export interface TicketRow {
  id: number;
  inverter_id: number;
  serial_number: string;
  title: string;
  severity: string;
  status: "open" | "acknowledged" | "resolved" | string;
  notes: string;
  created_at: string;
  updated_at: string;
}

export interface OverviewResponse {
  plant: PlantSummaryData | null;
  inverters: InverterRow[];
  tickets: TicketRow[];
  degradation: DegradationTrend;
}

export interface AuthUser {
  email: string;
  full_name: string;
  role: string;
}

export interface TelemetryPayload {
  serial_number: string;
  irradiance_wm2: number;
  dc_power_kw: number;
  ac_power_kw: number;
  module_temp_c: number;
}
