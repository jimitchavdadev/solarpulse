<script setup lang="ts">
import type { AuthUser } from "../types/solar";

defineProps<{
  user: AuthUser | null;
  plantCode?: string;
}>();

const emit = defineEmits<{
  openLogin: [];
  logout: [];
  refresh: [];
}>();
</script>

<template>
  <header class="hdr">
    <div>
      <h1 class="brand-title">SolarPulse</h1>
      <div class="sub">
        Renewable Energy Monitoring &amp; Inverter Health
        <span v-if="plantCode"> · {{ plantCode }}</span>
      </div>
    </div>
    <div class="row-gap">
      <button type="button" class="btn secondary" @click="emit('refresh')">Refresh</button>
      <template v-if="user">
        <span class="badge info" data-testid="user-badge">{{ user.full_name }} ({{ user.role }})</span>
        <button type="button" class="btn secondary" @click="emit('logout')">Sign Out</button>
      </template>
      <button v-else type="button" class="btn primary" @click="emit('openLogin')">Sign In</button>
    </div>
  </header>
</template>
