<script setup lang="ts">
import { ref } from "vue";

defineProps<{
  open: boolean;
  loading: boolean;
  errorMsg: string;
}>();

const emit = defineEmits<{
  close: [];
  submit: [email: string, password: string];
}>();

const email = ref("engineer@solarpulse.io");
const password = ref("");

function fillDemo(role: "engineer" | "viewer") {
  email.value = role === "engineer" ? "engineer@solarpulse.io" : "viewer@solarpulse.io";
  password.value = role === "engineer" ? "SolarPass123!" : "ViewerPass123!";
}

function handleSubmit() {
  emit("submit", email.value.trim(), password.value);
}
</script>

<template>
  <div v-if="open" class="modal-backdrop" @keydown.esc="emit('close')">
    <div class="modal" role="dialog" aria-modal="true" aria-labelledby="login-modal-title">
      <div class="row-between" style="margin-bottom: 0.75rem">
        <h2 id="login-modal-title" class="section-title" style="margin: 0">Operator Sign In</h2>
        <button type="button" class="btn secondary sm" aria-label="Close sign in dialog" @click="emit('close')">
          Close
        </button>
      </div>

      <p class="sub" style="margin: 0 0 0.75rem">
        Authenticate to ingest telemetry or manage maintenance tickets.
      </p>

      <div v-if="errorMsg" class="banner error" role="alert" style="margin-bottom: 0.75rem">{{ errorMsg }}</div>

      <form @submit.prevent="handleSubmit" style="display: flex; flex-direction: column; gap: 0.75rem">
        <div class="field">
          <label for="login-email">Email</label>
          <input id="login-email" v-model="email" class="input" type="email" autocomplete="email" required />
        </div>
        <div class="field">
          <label for="login-password">Password</label>
          <input
            id="login-password"
            v-model="password"
            class="input"
            type="password"
            autocomplete="current-password"
            required
          />
        </div>

        <div class="row-gap">
          <button type="button" class="btn secondary sm" @click="fillDemo('engineer')">Demo Engineer</button>
          <button type="button" class="btn secondary sm" @click="fillDemo('viewer')">Demo Viewer</button>
        </div>

        <div class="row-between" style="margin-top: 0.25rem">
          <button type="button" class="btn secondary" @click="emit('close')">Cancel</button>
          <button type="submit" class="btn primary" :disabled="loading">
            {{ loading ? "Signing in..." : "Sign In" }}
          </button>
        </div>
      </form>
    </div>
  </div>
</template>
