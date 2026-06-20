<script setup lang="ts">
import { compactText } from '@/utils/format'
import AppCard from '@/components/common/AppCard.vue'
import EmptyState from '@/components/common/EmptyState.vue'

defineProps<{
  weatherInfo?: string | null
}>()
</script>

<template>
  <AppCard title="天气摘要" compact>
    <EmptyState
      v-if="!weatherInfo"
      title="暂无天气结果"
      description="天气模块当前没有返回可展示的摘要。"
    />
    <div v-else class="weather-card subtle-card">
      {{ compactText(weatherInfo) }}
    </div>
  </AppCard>
</template>

<style scoped>
.weather-card {
  padding: 16px;
  border-radius: 16px;
  line-height: 1.8;
}
</style>
