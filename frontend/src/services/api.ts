import type { AuthUser, InverterHistory, OverviewResponse, TelemetryPayload, TicketRow } from "../types/solar";

const API_BASE = (import.meta.env.VITE_API_BASE_URL || "").replace(/\/$/, "");

export class ApiError extends Error {
  status: number;
  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, options);
  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      const body = (await res.json()) as { detail?: string };
      if (body?.detail) detail = typeof body.detail === "string" ? body.detail : JSON.stringify(body.detail);
    } catch {
      // keep fallback detail
    }
    throw new ApiError(res.status, detail);
  }
  return (await res.json()) as T;
}

export async function fetchOverview(ticketStatus?: string, severity?: string): Promise<OverviewResponse> {
  const params = new URLSearchParams();
  if (ticketStatus) params.set("ticket_status", ticketStatus);
  if (severity) params.set("severity", severity);
  const qs = params.toString() ? `?${params.toString()}` : "";
  return request<OverviewResponse>(`/api/v1/overview${qs}`);
}

export async function fetchInverterTelemetry(serialNumber: string, limit = 24): Promise<InverterHistory> {
  return request<InverterHistory>(`/api/v1/inverters/${encodeURIComponent(serialNumber)}/telemetry?limit=${limit}`);
}

export async function login(email: string, password: string): Promise<{ access_token: string } & AuthUser> {
  return request<{ access_token: string } & AuthUser>("/api/v1/auth/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
}

export async function fetchMe(token: string): Promise<AuthUser> {
  return request<AuthUser>("/api/v1/auth/me", {
    headers: { Authorization: `Bearer ${token}` },
  });
}

export async function ingestTelemetry(
  token: string,
  payload: TelemetryPayload,
): Promise<{ serial_number: string; status: string; efficiency_pct: number; performance_ratio: number; fault_code: string }> {
  return request("/api/v1/telemetry", {
    method: "POST",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
    body: JSON.stringify(payload),
  });
}

export async function updateTicket(
  token: string,
  ticketId: number,
  status: "open" | "acknowledged" | "resolved",
  notes?: string,
): Promise<TicketRow> {
  return request<TicketRow>(`/api/v1/tickets/${ticketId}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
    body: JSON.stringify({ status, notes }),
  });
}
