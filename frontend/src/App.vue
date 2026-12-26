<script setup lang="ts">
import { onMounted, ref, watch } from "vue";
import AppHeader from "./components/AppHeader.vue";
import InverterGrid from "./components/InverterGrid.vue";
import LoginModal from "./components/LoginModal.vue";
import PlantSummary from "./components/PlantSummary.vue";
import TelemetryForm from "./components/TelemetryForm.vue";
import TelemetryHistory from "./components/TelemetryHistory.vue";
import TicketPanel from "./components/TicketPanel.vue";
import {
  ApiError,
  fetchInverterTelemetry,
  fetchMe,
  fetchOverview,
  ingestTelemetry,
  login,
  updateTicket,
} from "./services/api";
import type {
  AuthUser,
  DegradationTrend,
  InverterHistory,
  InverterRow,
  PlantSummaryData,
  TelemetryPayload,
  TicketRow,
} from "./types/solar";

const TOKEN_KEY = "solarpulse_token";

const plant = ref<PlantSummaryData | null>(null);
const inverters = ref<InverterRow[]>([]);
const tickets = ref<TicketRow[]>([]);
const degradation = ref<DegradationTrend>({ slope_per_interval: 0, status: "insufficient_data", sample_count: 0 });
const selectedSerial = ref("INV-MJ-01");
const history = ref<InverterHistory | null>(null);
const historyLoading = ref(false);

const token = ref(localStorage.getItem(TOKEN_KEY) || "");
const user = ref<AuthUser | null>(null);
const loginOpen = ref(false);
const loginLoading = ref(false);
const loginError = ref("");

const statusFilter = ref("");
const severityFilter = ref("");
const submitting = ref(false);
const updatingTicketId = ref<number | null>(null);
const statusMsg = ref("");
const errorMsg = ref("");

async function loadOverview() {
  errorMsg.value = "";
  try {
    const data = await fetchOverview(statusFilter.value || undefined, severityFilter.value || undefined);
    plant.value = data.plant;
    inverters.value = data.inverters;
    tickets.value = data.tickets;
    degradation.value = data.degradation;
    if (data.inverters.length && !data.inverters.some((i) => i.serial_number === selectedSerial.value)) {
      selectedSerial.value = data.inverters[0].serial_number;
    }
  } catch (err) {
    errorMsg.value = err instanceof Error ? err.message : "Failed to load solar overview";
  }
}

async function loadHistory(serial: string) {
  if (!serial) return;
  historyLoading.value = true;
  try {
    history.value = await fetchInverterTelemetry(serial, 24);
  } catch (err) {
    errorMsg.value = err instanceof Error ? err.message : "Failed to load inverter telemetry";
  } finally {
    historyLoading.value = false;
  }
}

async function restoreSession() {
  if (!token.value) return;
  try {
    user.value = await fetchMe(token.value);
  } catch {
    token.value = "";
    user.value = null;
    localStorage.removeItem(TOKEN_KEY);
  }
}

async function handleLogin(email: string, password: string) {
  loginLoading.value = true;
  loginError.value = "";
  try {
    const res = await login(email, password);
    token.value = res.access_token;
    user.value = { email: res.email, full_name: res.full_name, role: res.role };
    localStorage.setItem(TOKEN_KEY, res.access_token);
    loginOpen.value = false;
    statusMsg.value = `Signed in as ${res.full_name} (${res.role})`;
  } catch (err) {
    loginError.value = err instanceof Error ? err.message : "Sign in failed";
  } finally {
    loginLoading.value = false;
  }
}

function handleLogout() {
  token.value = "";
  user.value = null;
  localStorage.removeItem(TOKEN_KEY);
  statusMsg.value = "Signed out";
}

function handleAuthExpiry(err: unknown): boolean {
  if (err instanceof ApiError && err.status === 401) {
    handleLogout();
    errorMsg.value = "Session expired. Please sign in again.";
    return true;
  }
  return false;
}

async function handleIngest(payload: TelemetryPayload) {
  if (!token.value) return;
  submitting.value = true;
  errorMsg.value = "";
  try {
    const res = await ingestTelemetry(token.value, payload);
    statusMsg.value = `${res.serial_number}: PR=${res.performance_ratio}, Eff=${res.efficiency_pct}%, Fault=${res.fault_code}`;
    selectedSerial.value = res.serial_number;
    await Promise.all([loadOverview(), loadHistory(res.serial_number)]);
  } catch (err) {
    if (!handleAuthExpiry(err)) {
      errorMsg.value = err instanceof Error ? err.message : "Telemetry ingestion failed";
    }
  } finally {
    submitting.value = false;
  }
}

async function handleTicketTransition(ticketId: number, nextStatus: "open" | "acknowledged" | "resolved") {
  if (!token.value) return;
  updatingTicketId.value = ticketId;
  errorMsg.value = "";
  try {
    const updated = await updateTicket(token.value, ticketId, nextStatus);
    statusMsg.value = `Ticket #${updated.id} updated to ${updated.status}`;
    await loadOverview();
  } catch (err) {
    if (!handleAuthExpiry(err)) {
      errorMsg.value = err instanceof Error ? err.message : "Failed to update ticket";
    }
  } finally {
    updatingTicketId.value = null;
  }
}

watch([statusFilter, severityFilter], loadOverview);
watch(selectedSerial, (serial) => loadHistory(serial));

onMounted(async () => {
  await Promise.all([restoreSession(), loadOverview()]);
  await loadHistory(selectedSerial.value);
});
</script>

<template>
  <div class="shell">
    <a href="#main-content" class="skip-link">Skip to main content</a>
    <AppHeader :user="user" :plant-code="plant?.code" @open-login="loginOpen = true" @logout="handleLogout" @refresh="loadOverview" />

    <main id="main-content" class="container">
      <div v-if="statusMsg" class="banner" role="status" aria-live="polite">{{ statusMsg }}</div>
      <div v-if="errorMsg" class="banner error" role="alert">{{ errorMsg }}</div>

      <PlantSummary :plant="plant" :inverters="inverters" :tickets="tickets" :degradation="degradation" />
      <InverterGrid :inverters="inverters" :selected-serial="selectedSerial" @select="selectedSerial = $event" />

      <div class="two-col">
        <TelemetryHistory :history="history" :loading="historyLoading" />
        <TelemetryForm :inverters="inverters" :user="user" :submitting="submitting" @submit="handleIngest" />
      </div>

      <TicketPanel
        v-model:status-filter="statusFilter"
        v-model:severity-filter="severityFilter"
        :tickets="tickets"
        :user="user"
        :updating-id="updatingTicketId"
        @transition="handleTicketTransition"
      />
    </main>

    <LoginModal :open="loginOpen" :loading="loginLoading" :error-msg="loginError" @close="loginOpen = false" @submit="handleLogin" />
  </div>
</template>
