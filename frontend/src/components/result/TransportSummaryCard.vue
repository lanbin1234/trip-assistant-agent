<script setup lang="ts">
import type { TransportOption } from '@/types/trip'
import { formatDurationMinutes, formatPrice } from '@/utils/format'
import AppCard from '@/components/common/AppCard.vue'
import EmptyState from '@/components/common/EmptyState.vue'

defineProps<{
  transport?: TransportOption | null
}>()
</script>

<template>
  <AppCard title="交通摘要" compact>
    <EmptyState
      v-if="!transport"
      title="暂无交通结果"
      description="当前计划没有可展示的交通方案。"
    />

    <div v-else class="summary-stack">
      <div class="headline">{{ transport.from_name }} → {{ transport.to_name }}</div>
      <div class="meta-line">
        {{ transport.transport_type }}<span v-if="transport.train_code"> · {{ transport.train_code }}</span>
      </div>
      <div class="data-row">
        <div class="data-pill subtle-card">
          <span class="faint-text">出发</span>
          <strong>{{ transport.departure_time || '待补充' }}</strong>
        </div>
        <div class="data-pill subtle-card">
          <span class="faint-text">到达</span>
          <strong>{{ transport.arrival_time || '待补充' }}</strong>
        </div>
        <div class="data-pill subtle-card">
          <span class="faint-text">耗时</span>
          <strong>{{ formatDurationMinutes(transport.duration_minutes) }}</strong>
        </div>
        <div class="data-pill subtle-card">
          <span class="faint-text">价格</span>
          <strong>{{ formatPrice(transport.price) }}</strong>
        </div>
      </div>
      <div v-if="transport.summary" class="muted-text">{{ transport.summary }}</div>
    </div>
  </AppCard>
</template>

<style scoped>
.summary-stack {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.headline {
  font-size: 18px;
  font-weight: 700;
}

.meta-line {
  color: var(--text-subtle);
}

.data-row {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
}

.data-pill {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  padding: 12px;
  border-radius: 14px;
}
</style>
