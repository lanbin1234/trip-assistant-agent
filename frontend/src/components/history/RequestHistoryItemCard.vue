<script setup lang="ts">
import type { TripRequestHistoryItem } from '@/types/api'
import { formatCurrency, formatDate, formatDateTime } from '@/utils/format'

defineProps<{
  item: TripRequestHistoryItem
}>()

const emit = defineEmits<{
  open: [requestId: string]
}>()
</script>

<template>
  <button class="history-item subtle-card" type="button" @click="emit('open', item.request_id)">
    <div class="history-top">
      <div class="history-route">{{ item.origin }} → {{ item.destination }}</div>
      <div class="history-id mono-text">{{ item.request_id }}</div>
    </div>
    <div class="history-meta">
      {{ formatDate(item.departure_date) }} · {{ item.days }} 天 · {{ item.pace || '综合节奏' }}
    </div>
    <div class="history-bottom">
      <span>预算 {{ formatCurrency(item.budget) }}</span>
      <span>{{ formatDateTime(item.created_at) }}</span>
    </div>
  </button>
</template>

<style scoped>
.history-item {
  width: 100%;
  border: 0;
  text-align: left;
  padding: 14px;
  border-radius: 16px;
  cursor: pointer;
  transition:
    transform 0.18s ease,
    border-color 0.18s ease,
    box-shadow 0.18s ease;
}

.history-item:hover {
  transform: translateY(-1px);
  box-shadow: 0 10px 24px rgba(19, 40, 58, 0.08);
}

.history-top {
  display: flex;
  justify-content: space-between;
  gap: 12px;
}

.history-route {
  font-weight: 700;
}

.history-id {
  color: var(--text-faint);
  font-size: 12px;
}

.history-meta,
.history-bottom {
  margin-top: 8px;
  color: var(--text-subtle);
  font-size: 13px;
}

.history-bottom {
  display: flex;
  justify-content: space-between;
  gap: 12px;
}
</style>
