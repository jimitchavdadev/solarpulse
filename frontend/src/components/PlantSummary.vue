<script setup lang="ts">
import { computed } from "vue";
import type { DegradationTrend, InverterRow, PlantSummaryData, TicketRow } from "../types/solar";
import { formatSlope } from "../utils/solar";

const props = defineProps<{
  plant: PlantSummaryData | null;
  inverters: InverterRow[];
  tickets: TicketRow[];
  degradation: DegradationTrend;
}>();

const totalAcKw = computed(() =>
  Math.round(props.inverters.reduce((acc, inv) => acc + inv.ac_power_kw, 0) * 10) / 10,
);
const avgPr = computed(() => {
  if (!props.inverters.length) return 0;
  const sum = props.inverters.reduce((acc, inv) => acc + inv.performance_ratio, 0);
  return Math.round((sum / props.inverters.length) * 1000) / 1000;
});
const openTickets = computed(() => props.tickets.filter((t) => t.status !== "resolved").length);
</script>

<template>
  <section aria-labelledby="plant-summary-heading" class="grid">
    <h2 id="plant-summary-heading" class="skip-link">Plant Overview</h2>
    <article class="card">
      <div class="sub">{{ plant ? `${plant.code} · ${plant.region}` : "Plant Site" }}</div>
      <div class="kpi">{{ plant ? plant.name : "Solar Array" }}</div>
      <div class="sub">
        DC Capacity: {{ plant ? plant.dc_capacity_kw : 0 }} kW · Tilt: {{ plant ? plant.tilt_deg : 0 }}°
      </div>
    </article>

    <article class="card">
      <div class="sub">Live Fleet Output</div>
      <div class="kpi" data-testid="fleet-ac-kw">{{ totalAcKw }} kW</div>
      <div class="sub">Avg PR: <strong>{{ avgPr }}</strong> · Open Tickets: <strong>{{ openTickets }}</strong></div>
    </article>

    <article class="card">
      <div class="sub">Fleet Degradation Trend (Linear Regression)</div>
      <div class="kpi" data-testid="fleet-degradation-slope">{{ formatSlope(degradation.slope_per_interval) }}</div>
      <div class="row-gap">
        <span class="badge" :class="degradation.status === 'degrading' ? 'err' : 'ok'">
          {{ degradation.status }}
        </span>
        <span class="sub">{{ degradation.sample_count }} daytime samples</span>
      </div>
    </article>
  </section>
</template>
