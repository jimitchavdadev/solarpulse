<script setup lang="ts">
import { onMounted, ref } from "vue";

interface InverterRow {
  serial_number: string;
  model: string;
  rated_kw: number;
  ac_power_kw: number;
  performance_ratio: number;
  efficiency_pct: number;
  fault_code: string;
}

const inverters = ref<InverterRow[]>([]);
const tickets = ref<Array<{ id: number; title: string; severity: string; status: string }>>([]);
const token = ref("");
const statusMsg = ref("");

async function loadOverview() {
  const res = await fetch("http://localhost:8103/api/v1/overview");
  if (res.ok) {
    const data = await res.json();
    inverters.value = data.inverters;
    tickets.value = data.tickets;
  }
}

async function signIn() {
  const res = await fetch("http://localhost:8103/api/v1/auth/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email: "engineer@solarpulse.io", password: "SolarPass123!" }),
  });
  if (res.ok) {
    const d = await res.json();
    token.value = d.access_token;
    statusMsg.value = `Signed in as ${d.full_name}`;
  }
}

async function simulateFault() {
  if (!token.value) return;
  const res = await fetch("http://localhost:8103/api/v1/telemetry", {
    method: "POST",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${token.value}` },
    body: JSON.stringify({
      serial_number: "INV-MJ-01",
      irradiance_wm2: 880,
      dc_power_kw: 1450,
      ac_power_kw: 0,
      module_temp_c: 54,
    }),
  });
  if (res.ok) {
    statusMsg.value = "Telemetry ingested & fault ticket evaluated";
    await loadOverview();
  }
}

onMounted(loadOverview);
</script>

<template>
  <div class="shell">
    <header class="hdr">
      <div>
        <strong>SolarPulse</strong>
        <div class="sub">Renewable Energy Monitoring & Inverter Health</div>
      </div>
      <div>
        <button v-if="!token" class="btn primary" @click="signIn">Engineer Sign In</button>
        <button v-else class="btn primary" @click="simulateFault">Test Inverter Fault</button>
      </div>
    </header>

    <main class="container">
      <p v-if="statusMsg" class="msg">{{ statusMsg }}</p>
      <section class="grid">
        <article v-for="inv in inverters" :key="inv.serial_number" class="card">
          <div class="sub">{{ inv.serial_number }} · {{ inv.model }}</div>
          <div class="kpi">{{ inv.ac_power_kw }} kW</div>
          <div>PR: <strong>{{ inv.performance_ratio }}</strong> · Eff: {{ inv.efficiency_pct }}%</div>
          <div class="badge" :class="inv.fault_code === 'NONE' ? 'ok' : 'err'">{{ inv.fault_code }}</div>
        </article>
      </section>

      <section class="card" style="margin-top: 1rem;">
        <h2>Maintenance Tickets ({{ tickets.length }})</h2>
        <ul>
          <li v-for="t in tickets" :key="t.id">
            <strong>{{ t.title }}</strong> — {{ t.severity }} ({{ t.status }})
          </li>
        </ul>
      </section>
    </main>
  </div>
</template>

<style scoped>
.shell { min-height: 100vh; background: #0f1410; color: #eef5ec; font-family: system-ui, sans-serif; }
.hdr { display: flex; justify-content: space-between; align-items: center; padding: 1rem 1.5rem; background: #161f18; border-bottom: 1px solid #28382b; }
.sub { font-size: 0.82rem; color: #9db39f; }
.container { max-width: 1200px; margin: 0 auto; padding: 1.25rem; }
.grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 1rem; }
.card { background: #161f18; border: 1px solid #28382b; border-radius: 10px; padding: 1rem; }
.kpi { font-size: 1.75rem; font-weight: 800; color: #facc15; margin: 0.25rem 0; }
.btn { padding: 0.45rem 0.9rem; border-radius: 8px; border: none; cursor: pointer; font-weight: 700; }
.primary { background: #facc15; color: #1a1804; }
.badge { display: inline-block; margin-top: 0.5rem; padding: 0.15rem 0.55rem; border-radius: 999px; font-size: 0.75rem; }
.ok { background: #14532d; }
.err { background: #7f1d1d; }
.msg { color: #facc15; }
</style>
