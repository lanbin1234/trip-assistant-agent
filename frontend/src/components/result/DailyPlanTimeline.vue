<script setup lang="ts">
import type { DailyPlan } from '@/types/trip'
import EmptyState from '@/components/common/EmptyState.vue'
import DailyPlanCard from '@/components/result/DailyPlanCard.vue'

defineProps<{
  dailyPlans: DailyPlan[]
}>()
</script>

<template>
  <EmptyState
    v-if="dailyPlans.length === 0"
    title="暂无每日行程"
    description="当前计划还没有生成可展示的每日安排。"
  />

  <div v-else class="timeline-wrap">
    <DailyPlanCard v-for="plan in dailyPlans" :key="`${plan.day_index}-${plan.date}`" :plan="plan" />
  </div>
</template>

<style scoped>
.timeline-wrap {
  display: grid;
  gap: 16px;
}
</style>
