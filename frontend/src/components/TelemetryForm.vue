<script setup lang="ts">
import { computed, ref, watch } from "vue";
import type { AuthUser, InverterRow, TelemetryPayload } from "../types/solar";
import { TELEMETRY_PRESETS, type TelemetryPreset } from "../utils/solar";

const props = defineProps<{
  inverters: InverterRow[];
  user: AuthUser | null;
  submitting: boolean;
}>();

const emit = defineEmits<{
  submit: [payload: TelemetryPayload];
}>();

const serialNumber = ref("INV-MJ-01");
const irradiance = ref(880);
const dcPower = ref(1450);
const acPower = ref(0);
const moduleTemp = ref(54);

watch(
  () => props.inverters,
  (list) => {
    if (list.length && !list.some((i) => i.serial_number === serialNumber.value)) {
      serialNumber.value = list[0].serial_number;
    }
  },
  { immediate: true },
);

const canIngest = computed(() => props.user?.role === "engineer" || props.user?.role === "admin");

function applyPreset(p: TelemetryPreset) {
  irradiance.value = p.irradiance_wm2;
  dcPower.value = p.dc_power_kw;
  acPower.value = p.ac_power_kw;
  moduleTemp.value = p.module_temp_c;
}

function handleSubmit() {
  emit("submit", {
    serial_number: serialNumber.value,
    irradiance_wm2: Number(irradiance.value),
    dc_power_kw: Number(dcPower.value),
    ac_power_kw: Number(acPower.value),
    module_temp_c: Number(moduleTemp.value),
  });
}
</script>

<template>
  <section class="card" aria-labelledby="ingest-heading">
    <h2 id="ingest-heading" class="section-title">Ingest Inverter Telemetry</h2>

    <p v-if="!user" class="sub" style="margin: 0 0 0.75rem">
      Sign in as an <strong>engineer</strong> to submit live telemetry readings.
    </p>
    <p v-else-if="!canIngest" class="banner" style="margin: 0 0 0.75rem">
      Signed in as <strong>{{ user.role }}</strong> (read-only). Telemetry ingestion requires engineer role.
    </p>

    <div class="row-gap" style="margin-bottom: 0.75rem">
      <button
        v-for="p in TELEMETRY_PRESETS"
        :key="p.id"
        type="button"
        class="btn secondary sm"
        @click="applyPreset(p)"
      >
        {{ p.label }}
      </button>
    </div>

    <form @submit.prevent="handleSubmit" style="display: flex; flex-direction: column; gap: 0.75rem">
      <div class="field-grid">
        <div class="field">
          <label for="tel-serial">Inverter</label>
          <select id="tel-serial" v-model="serialNumber" class="input">
            <option v-for="inv in inverters" :key="inv.serial_number" :value="inv.serial_number">
              {{ inv.serial_number }}
            </option>
          </select>
        </div>
        <div class="field">
          <label for="tel-irr">Irradiance (W/m²)</label>
          <input id="tel-irr" v-model.number="irradiance" class="input" type="number" min="0" max="1500" step="0.1" required />
        </div>
        <div class="field">
          <label for="tel-dc">DC Power (kW)</label>
          <input id="tel-dc" v-model.number="dcPower" class="input" type="number" min="0" max="100000" step="0.1" required />
        </div>
        <div class="field">
          <label for="tel-ac">AC Power (kW)</label>
          <input id="tel-ac" v-model.number="acPower" class="input" type="number" min="0" max="100000" step="0.1" required />
        </div>
        <div class="field">
          <label for="tel-temp">Module Temp (°C)</label>
          <input id="tel-temp" v-model.number="moduleTemp" class="input" type="number" min="-30" max="120" step="0.1" required />
        </div>
      </div>

      <div>
        <button type="submit" class="btn primary" :disabled="!canIngest || submitting">
          {{ submitting ? "Submitting..." : "Submit Telemetry" }}
        </button>
      </div>
    </form>
  </section>
</template>
