<script setup lang="ts">
import type { DailyPlan } from '@/types/trip'
import { compactText, formatCurrency, joinAsSentence } from '@/utils/format'

defineProps<{
  plan: DailyPlan
}>()
</script>

<template>
  <div class="daily-card glass-card">
    <div class="daily-header">
      <div>
        <div class="daily-day">Day {{ plan.day_index }}</div>
        <div class="daily-title">{{ plan.theme || `第 ${plan.day_index} 天安排` }}</div>
        <div class="daily-meta">{{ plan.date }}<span v-if="plan.area_hint"> · {{ plan.area_hint }}</span></div>
      </div>
      <div class="cost-chip subtle-card">预算 {{ formatCurrency(plan.estimated_cost) }}</div>
    </div>

    <div class="daily-summary">
      {{ compactText(plan.day_summary, '当天安排已经整理完成，可以直接参考下面的时间分配。') }}
    </div>

    <div class="slot-grid">
      <div class="slot-item subtle-card">
        <div class="slot-label">上午</div>
        <div class="slot-content">{{ joinAsSentence(plan.morning_plan, '这一天上午不安排固定行程。') }}</div>
      </div>
      <div class="slot-item subtle-card">
        <div class="slot-label">下午</div>
        <div class="slot-content">{{ joinAsSentence(plan.afternoon_plan, '这一天下午不安排固定行程。') }}</div>
      </div>
      <div class="slot-item subtle-card">
        <div class="slot-label">晚上</div>
        <div class="slot-content">{{ joinAsSentence(plan.evening_plan, '这一天晚上以自由活动为主。') }}</div>
      </div>
    </div>

    <div class="detail-grid">
      <div v-if="plan.transport_advice" class="detail-item">
        <div class="detail-label">出行提醒</div>
        <div class="detail-text">{{ compactText(plan.transport_advice) }}</div>
      </div>
      <div v-if="plan.weather_summary" class="detail-item">
        <div class="detail-label">天气提示</div>
        <div class="detail-text">{{ compactText(plan.weather_summary) }}</div>
      </div>
      <div v-if="plan.tips.length > 0" class="detail-item detail-item--wide">
        <div class="detail-label">注意事项</div>
        <div class="detail-text">{{ joinAsSentence(plan.tips) }}</div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.daily-card {
  padding: 20px;
  border-radius: var(--radius-card);
}

.daily-header {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  align-items: flex-start;
}

.daily-day {
  color: var(--brand);
  font-size: 13px;
  font-weight: 700;
  text-transform: uppercase;
}

.daily-title {
  margin-top: 4px;
  font-size: 22px;
  font-weight: 700;
}

.daily-meta {
  margin-top: 6px;
  color: var(--text-subtle);
}

.cost-chip {
  padding: 10px 14px;
  border-radius: 14px;
  font-weight: 700;
}

.daily-summary {
  margin-top: 16px;
  line-height: 1.8;
  color: var(--text-main);
}

.slot-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px;
  margin-top: 18px;
}

.slot-item {
  padding: 14px;
  border-radius: 16px;
}

.slot-label {
  color: var(--brand);
  font-weight: 700;
}

.slot-content {
  margin-top: 8px;
  line-height: 1.8;
}

.detail-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14px 18px;
  margin-top: 20px;
}

.detail-item--wide {
  grid-column: 1 / -1;
}

.detail-label {
  font-weight: 700;
}

.detail-text {
  margin-top: 8px;
  color: var(--text-subtle);
  line-height: 1.8;
}

@media (max-width: 900px) {
  .slot-grid,
  .detail-grid {
    grid-template-columns: 1fr;
  }

  .detail-item--wide {
    grid-column: auto;
  }
}
</style>
