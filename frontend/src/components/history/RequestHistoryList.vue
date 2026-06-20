<script setup lang="ts">
import type { TripRequestHistoryItem } from '@/types/api'
import EmptyState from '@/components/common/EmptyState.vue'
import RequestHistoryItemCard from '@/components/history/RequestHistoryItemCard.vue'

defineProps<{
  items: TripRequestHistoryItem[]
}>()

const emit = defineEmits<{
  open: [requestId: string]
}>()
</script>

<template>
  <EmptyState
    v-if="items.length === 0"
    title="当前会话还没有历史请求"
    description="先去首页生成一份计划，后面这里会自动积累历史记录。"
  />

  <div v-else class="history-list">
    <RequestHistoryItemCard v-for="item in items" :key="item.request_id" :item="item" @open="emit('open', $event)" />
  </div>
</template>

<style scoped>
.history-list {
  display: grid;
  gap: 12px;
}
</style>
