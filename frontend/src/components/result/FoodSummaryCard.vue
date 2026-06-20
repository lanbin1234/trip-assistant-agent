<script setup lang="ts">
import type { FoodInfo } from '@/types/trip'
import { formatPrice, joinAsSentence } from '@/utils/format'
import AppCard from '@/components/common/AppCard.vue'
import EmptyState from '@/components/common/EmptyState.vue'

defineProps<{
  foods: FoodInfo[]
}>()
</script>

<template>
  <AppCard title="美食摘要" compact>
    <EmptyState
      v-if="foods.length === 0"
      title="暂无美食结果"
      description="当前方案没有附带美食推荐，可能是该模块超时或没有查到。"
    />

    <div v-else class="food-list">
      <div v-for="food in foods.slice(0, 3)" :key="food.name" class="food-item subtle-card">
        <div class="food-title">{{ food.name }}</div>
        <div class="food-meta">{{ food.food_type || '类型待补充' }} · 人均 {{ formatPrice(food.avg_price_per_person) }}</div>
        <div class="food-desc">{{ food.address || food.description || '暂无位置说明' }}</div>
        <div class="food-dishes">{{ joinAsSentence(food.recommended_dishes, '暂无推荐菜说明') }}</div>
      </div>
    </div>
  </AppCard>
</template>

<style scoped>
.food-list {
  display: grid;
  gap: 10px;
}

.food-item {
  padding: 14px;
  border-radius: 16px;
}

.food-title {
  font-weight: 700;
}

.food-meta,
.food-desc,
.food-dishes {
  margin-top: 8px;
  color: var(--text-subtle);
  font-size: 13px;
  line-height: 1.7;
}
</style>
