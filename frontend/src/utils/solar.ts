export interface TelemetryPreset {
  id: string;
  label: string;
  irradiance_wm2: number;
  dc_power_kw: number;
  ac_power_kw: number;
  module_temp_c: number;
}

export const TELEMETRY_PRESETS: TelemetryPreset[] = [
  { id: "normal", label: "Normal Sun", irradiance_wm2: 850, dc_power_kw: 1955, ac_power_kw: 1877, module_temp_c: 42 },
  { id: "trip", label: "Inverter Trip", irradiance_wm2: 880, dc_power_kw: 1450, ac_power_kw: 0, module_temp_c: 54 },
  { id: "thermal", label: "Thermal Derating", irradiance_wm2: 920, dc_power_kw: 1700, ac_power_kw: 1580, module_temp_c: 79 },
  { id: "soiling", label: "Low PR Soiling", irradiance_wm2: 800, dc_power_kw: 1150, ac_power_kw: 1080, module_temp_c: 46 },
];

export function calcPR(acKw: number, ratedKw: number, irr: number): number {
  if (irr <= 10 || ratedKw <= 0) return 0;
  const expected = ratedKw * (irr / 1000);
  return Math.min(1.15, Math.round((acKw / Math.max(0.1, expected)) * 1000) / 1000);
}

export function calcEfficiency(acKw: number, dcKw: number): number {
  if (dcKw <= 0) return 0;
  return Math.min(100, Math.round((acKw / dcKw) * 10000) / 100);
}

export function formatSlope(slope: number): string {
  const sign = slope > 0 ? "+" : "";
  return `${sign}${slope.toFixed(5)} / interval`;
}

export function formatShortTime(iso: string): string {
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  return d.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
}

export function badgeClassForFault(fault: string): string {
  if (fault === "NONE") return "badge ok";
  if (fault === "INVERTER_TRIP") return "badge err";
  return "badge warn";
}
