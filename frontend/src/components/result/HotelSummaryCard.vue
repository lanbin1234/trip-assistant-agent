<script setup lang="ts">
import type { HotelInfo } from '@/types/trip'
import { formatPrice, joinAsSentence } from '@/utils/format'
import AppCard from '@/components/common/AppCard.vue'
import EmptyState from '@/components/common/EmptyState.vue'

defineProps<{
  hotels: HotelInfo[]
}>()
</script>

<template>
  <AppCard title="酒店摘要" compact>
    <EmptyState
      v-if="hotels.length === 0"
      title="暂无酒店结果"
      description="当前计划没有可展示的酒店推荐。"
    />

    <div v-else class="list-stack">
      <div v-for="hotel in hotels.slice(0, 3)" :key="hotel.name" class="item-card subtle-card">
        <div class="item-title">{{ hotel.name }}</div>
        <div class="item-meta">{{ hotel.star_rating || '星级待补充' }} · {{ formatPrice(hotel.price_per_night) }}/晚</div>
        <div class="item-desc">{{ hotel.address || hotel.description || '暂无位置说明' }}</div>
        <div v-if="hotel.hotel_tags.length > 0" class="item-tags">{{ joinAsSentence(hotel.hotel_tags, '暂无标签说明') }}</div>
      </div>
    </div>
  </AppCard>
</template>

<style scoped>
.list-stack {
  display: grid;
  gap: 10px;
}

.item-card {
  padding: 14px;
  border-radius: 16px;
}

.item-title {
  font-weight: 700;
}

.item-meta,
.item-desc,
.item-tags {
  margin-top: 8px;
  color: var(--text-subtle);
  line-height: 1.7;
  font-size: 13px;
}
</style>
