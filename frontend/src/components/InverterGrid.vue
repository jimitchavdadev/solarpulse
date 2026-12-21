<script setup lang="ts">
import type { InverterRow } from "../types/solar";
import { badgeClassForFault, formatSlope } from "../utils/solar";

defineProps<{
  inverters: InverterRow[];
  selectedSerial: string;
}>();

const emit = defineEmits<{
  select: [serial: string];
}>();
</script>

<template>
  <section aria-labelledby="inverters-heading">
    <h2 id="inverters-heading" class="section-title">Inverters ({{ inverters.length }})</h2>
    <div class="grid">
      <article
        v-for="inv in inverters"
        :key="inv.serial_number"
        class="card"
        :class="{ 'card-active': inv.serial_number === selectedSerial }"
        :data-testid="`inverter-card-${inv.serial_number}`"
      >
        <div class="row-between">
          <div class="sub">{{ inv.serial_number }} · {{ inv.model }}</div>
          <span class="badge" :class="inv.status === 'online' ? 'ok' : inv.status === 'fault' ? 'err' : 'warn'">
            {{ inv.status }}
          </span>
        </div>
        <div class="kpi">{{ inv.ac_power_kw }} kW</div>
        <div class="sub">
          PR: <strong>{{ inv.performance_ratio }}</strong> · Eff: <strong>{{ inv.efficiency_pct }}%</strong>
        </div>
        <div class="sub">
          Irr: {{ inv.irradiance_wm2 }} W/m² · Temp: {{ inv.module_temp_c }}°C
        </div>
        <div class="sub">Slope: {{ formatSlope(inv.degradation.slope_per_interval) }}</div>
        <div class="row-between" style="margin-top: 0.65rem">
          <span :class="badgeClassForFault(inv.fault_code)">{{ inv.fault_code }}</span>
          <button
            type="button"
            class="btn secondary sm"
            :aria-pressed="inv.serial_number === selectedSerial"
            @click="emit('select', inv.serial_number)"
          >
            {{ inv.serial_number === selectedSerial ? "Viewing History" : "View History" }}
          </button>
        </div>
      </article>
    </div>
  </section>
</template>
