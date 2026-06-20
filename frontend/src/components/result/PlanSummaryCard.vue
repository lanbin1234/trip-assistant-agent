<script setup lang="ts">
import type { TripPlanDetailResponse } from '@/types/api'
import type { TravelPlan } from '@/types/trip'
import { compactText, formatCurrency, formatDate } from '@/utils/format'
import AppCard from '@/components/common/AppCard.vue'

defineProps<{
  result: TripPlanDetailResponse
  plan: TravelPlan
}>()
</script>

<template>
  <AppCard title="计划总览">
    <template #extra>
      <div class="summary-extra">
        <a-tag color="gold" class="summary-tag">{{ result.recommended_plan_type || plan.plan_type }}</a-tag>
      </div>
    </template>

    <div class="summary-grid">
      <div class="hero-panel">
        <div class="hero-title">{{ plan.origin }} → {{ plan.destination }}</div>
        <div class="hero-subtitle">
          {{ formatDate(plan.departure_date) }} · {{ plan.days }} 天 · {{ plan.pace || '舒适节奏' }}
        </div>
        <p class="hero-reason">
          {{ compactText(result.recommended_reason || plan.recommend_reason, '这份计划基于当前查到的出行、住宿和游玩信息整理。') }}
        </p>
        <div class="hero-meta">
          <span class="pill-chip">预算参考 {{ formatCurrency(plan.total_estimated_cost ?? plan.budget) }}</span>
          <span v-if="plan.hotel_preference" class="pill-chip">住宿偏好 {{ plan.hotel_preference }}</span>
        </div>
      </div>

      <div class="facts-grid">
        <div class="fact-card subtle-card">
          <div class="fact-label">方案类型</div>
          <div class="fact-value">{{ plan.plan_type }}</div>
        </div>
        <div class="fact-card subtle-card">
          <div class="fact-label">偏好标签</div>
          <div class="fact-value fact-tags">
            <a-tag v-for="item in plan.preferences" :key="item">{{ item }}</a-tag>
          </div>
        </div>
      </div>
    </div>

    <div v-if="plan.highlights.length > 0" class="highlights-wrap">
      <div class="block-title">这次行程的亮点</div>
      <div class="highlight-list">
        <div v-for="item in plan.highlights" :key="item" class="highlight-item subtle-card">
          {{ item }}
        </div>
      </div>
    </div>
  </AppCard>
</template>

<style scoped>
.summary-extra {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.summary-tag {
  margin-inline-end: 0;
}

.summary-grid {
  display: grid;
  grid-template-columns: 1.25fr 1fr;
  gap: 18px;
}

.hero-panel {
  padding: 20px;
  border-radius: 22px;
  background: linear-gradient(135deg, rgba(15, 118, 110, 0.94), rgba(12, 78, 99, 0.94));
  color: #fff;
}

.hero-title {
  font-size: 30px;
  font-weight: 700;
  letter-spacing: -0.03em;
}

.hero-subtitle {
  margin-top: 8px;
  color: rgba(255, 255, 255, 0.82);
}

.hero-reason {
  margin: 18px 0;
  line-height: 1.7;
}

.hero-meta {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.hero-meta :deep(.pill-chip) {
  background: rgba(255, 255, 255, 0.12);
  color: #fff;
}

.facts-grid {
  display: grid;
  gap: 12px;
}

.fact-card {
  padding: 16px;
  border-radius: 18px;
}

.fact-label {
  color: var(--text-subtle);
  font-size: 13px;
}

.fact-value {
  margin-top: 8px;
  font-size: 16px;
  font-weight: 600;
}

.fact-tags :deep(.ant-tag) {
  margin-block: 6px 0;
}

.highlights-wrap {
  margin-top: 20px;
}

.block-title {
  margin-bottom: 12px;
  font-size: 15px;
  font-weight: 700;
}

.highlight-list {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px;
}

.highlight-item {
  padding: 14px;
  border-radius: 16px;
  line-height: 1.7;
}

@media (max-width: 960px) {
  .summary-grid,
  .highlight-list {
    grid-template-columns: 1fr;
  }
}
</style>
