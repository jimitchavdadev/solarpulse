<script setup lang="ts">
import { computed } from "vue";
import type { AuthUser, TicketRow } from "../types/solar";
import { formatShortTime } from "../utils/solar";

const props = defineProps<{
  tickets: TicketRow[];
  statusFilter: string;
  severityFilter: string;
  user: AuthUser | null;
  updatingId: number | null;
}>();

const emit = defineEmits<{
  "update:statusFilter": [value: string];
  "update:severityFilter": [value: string];
  transition: [ticketId: number, nextStatus: "open" | "acknowledged" | "resolved"];
}>();

const canEdit = computed(() => props.user?.role === "engineer" || props.user?.role === "admin");

function sevClass(sev: string): string {
  if (sev === "critical") return "badge err";
  if (sev === "high") return "badge warn";
  return "badge info";
}
</script>

<template>
  <section class="card" aria-labelledby="tickets-heading">
    <div class="row-between" style="margin-bottom: 0.75rem">
      <h2 id="tickets-heading" class="section-title" style="margin: 0">
        Maintenance Tickets ({{ tickets.length }})
      </h2>
      <div class="row-gap">
        <div class="field">
          <label for="filter-ticket-status">Status</label>
          <select
            id="filter-ticket-status"
            class="input"
            :value="statusFilter"
            @change="emit('update:statusFilter', ($event.target as HTMLSelectElement).value)"
          >
            <option value="">All Statuses</option>
            <option value="open">Open</option>
            <option value="acknowledged">Acknowledged</option>
            <option value="resolved">Resolved</option>
          </select>
        </div>
        <div class="field">
          <label for="filter-ticket-severity">Severity</label>
          <select
            id="filter-ticket-severity"
            class="input"
            :value="severityFilter"
            @change="emit('update:severityFilter', ($event.target as HTMLSelectElement).value)"
          >
            <option value="">All Severities</option>
            <option value="critical">Critical</option>
            <option value="high">High</option>
            <option value="medium">Medium</option>
          </select>
        </div>
      </div>
    </div>

    <p v-if="!tickets.length" class="sub" style="margin: 0">No maintenance tickets match the current filters.</p>

    <div v-else class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>ID</th>
            <th>Inverter</th>
            <th>Issue</th>
            <th>Severity</th>
            <th>Status</th>
            <th>Notes</th>
            <th>Updated</th>
            <th v-if="canEdit">Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="t in tickets" :key="t.id" :data-testid="`ticket-row-${t.id}`">
            <td>#{{ t.id }}</td>
            <td>{{ t.serial_number }}</td>
            <td><strong>{{ t.title }}</strong></td>
            <td><span :class="sevClass(t.severity)">{{ t.severity }}</span></td>
            <td><span class="badge" :class="t.status === 'resolved' ? 'ok' : 'warn'">{{ t.status }}</span></td>
            <td>{{ t.notes }}</td>
            <td>{{ formatShortTime(t.updated_at) }}</td>
            <td v-if="canEdit">
              <div class="row-gap">
                <button
                  v-if="t.status === 'open'"
                  type="button"
                  class="btn secondary sm"
                  :disabled="updatingId === t.id"
                  @click="emit('transition', t.id, 'acknowledged')"
                >
                  Acknowledge
                </button>
                <button
                  v-if="t.status !== 'resolved'"
                  type="button"
                  class="btn primary sm"
                  :disabled="updatingId === t.id"
                  @click="emit('transition', t.id, 'resolved')"
                >
                  Resolve
                </button>
                <button
                  v-else
                  type="button"
                  class="btn secondary sm"
                  :disabled="updatingId === t.id"
                  @click="emit('transition', t.id, 'open')"
                >
                  Reopen
                </button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </section>
</template>
