<script setup lang="ts">
import { computed } from "vue";
import type { InverterHistory } from "../types/solar";
import { badgeClassForFault, formatShortTime, formatSlope } from "../utils/solar";

const props = defineProps<{
  history: InverterHistory | null;
  loading: boolean;
}>();

const recentRows = computed(() => {
  if (!props.history) return [];
  return [...props.history.telemetry].reverse().slice(0, 8);
});

const sparkPoints = computed(() => {
  const pts = props.history?.telemetry ?? [];
  if (pts.length < 2) return "";
  return pts
    .map((p, idx) => {
      const x = (idx / (pts.length - 1)) * 280 + 10;
      const y = 66 - Math.min(1.15, Math.max(0, p.performance_ratio)) * 48;
      return `${x.toFixed(1)},${y.toFixed(1)}`;
    })
    .join(" ");
});
</script>

<template>
  <section class="card" aria-labelledby="history-heading">
    <div class="row-between" style="margin-bottom: 0.5rem">
      <h2 id="history-heading" class="section-title" style="margin: 0">
        Telemetry History {{ history ? `· ${history.serial_number}` : "" }}
      </h2>
      <span v-if="history" class="sub">
        Trend: {{ formatSlope(history.degradation.slope_per_interval) }} ({{ history.degradation.status }})
      </span>
    </div>

    <p v-if="loading" class="sub">Loading telemetry history...</p>
    <p v-else-if="!history || !history.telemetry.length" class="sub">Select an inverter to inspect telemetry.</p>

    <template v-else>
      <svg
        v-if="sparkPoints"
        viewBox="0 0 300 76"
        width="100%"
        height="76"
        role="img"
        :aria-label="`Performance ratio trend chart for ${history.serial_number}`"
        style="background: #0f1410; border: 1px solid #243327; border-radius: 8px; margin-bottom: 0.75rem"
      >
        <polyline fill="none" stroke="#facc15" stroke-width="2.5" :points="sparkPoints" />
      </svg>

      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Time</th>
              <th>Irr (W/m²)</th>
              <th>DC (kW)</th>
              <th>AC (kW)</th>
              <th>Temp (°C)</th>
              <th>PR</th>
              <th>Eff (%)</th>
              <th>Fault</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="row in recentRows" :key="row.id">
              <td>{{ formatShortTime(row.recorded_at) }}</td>
              <td>{{ row.irradiance_wm2 }}</td>
              <td>{{ row.dc_power_kw }}</td>
              <td>{{ row.ac_power_kw }}</td>
              <td>{{ row.module_temp_c }}</td>
              <td>{{ row.performance_ratio }}</td>
              <td>{{ row.efficiency_pct }}</td>
              <td>
                <span :class="badgeClassForFault(row.fault_code)">{{ row.fault_code }}</span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </template>
  </section>
</template>
