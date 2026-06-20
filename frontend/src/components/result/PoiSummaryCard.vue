<script setup lang="ts">
import type { DailyPlan } from '@/types/trip'
import AppCard from '@/components/common/AppCard.vue'
import EmptyState from '@/components/common/EmptyState.vue'

const props = defineProps<{
  dailyPlans: DailyPlan[]
}>()

function collectPoiNames(): string[] {
  const names = props.dailyPlans.flatMap((day) => day.pois.map((poi) => poi.name))
  return Array.from(new Set(names))
}
</script>

<template>
  <AppCard title="景点摘要" compact>
    <EmptyState
      v-if="collectPoiNames().length === 0"
      title="暂无景点结果"
      description="当前计划没有可展示的景点列表。"
    />

    <div v-else class="poi-wrap">
      <div class="poi-count subtle-card">共覆盖 {{ collectPoiNames().length }} 个重点地点</div>
      <div class="poi-tags">
        <a-tag v-for="item in collectPoiNames()" :key="item" class="poi-tag">{{ item }}</a-tag>
      </div>
    </div>
  </AppCard>
</template>

<style scoped>
.poi-wrap {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.poi-count {
  padding: 12px;
  border-radius: 14px;
  font-weight: 600;
}

.poi-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.poi-tag {
  margin-inline-end: 0;
  border-radius: 999px;
}
</style>
