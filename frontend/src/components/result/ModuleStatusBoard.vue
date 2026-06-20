<script setup lang="ts">
import { computed } from 'vue'
import type { ModuleStatusMap } from '@/types/common'
import { normalizeModuleStatuses } from '@/utils/status'
import AppCard from '@/components/common/AppCard.vue'
import EmptyState from '@/components/common/EmptyState.vue'
import StatusTag from '@/components/common/StatusTag.vue'

const props = defineProps<{
  statusMap: ModuleStatusMap
}>()

const items = computed(() => normalizeModuleStatuses(props.statusMap))
</script>

<template>
  <AppCard title="模块状态" subtitle="哪些模块查到了，哪些模块没查到，一眼看清。">
    <EmptyState
      v-if="items.length === 0"
      title="当前结果未附带模块状态"
      description="如果这是历史结果或刷新后的结果，后端可能没有返回当时的模块状态。"
    />

    <div v-else class="status-list">
      <div v-for="item in items" :key="item.key" class="status-item subtle-card">
        <div class="status-top">
          <div class="status-name">{{ item.label }}</div>
          <StatusTag :status="item.status" />
        </div>
        <div class="status-desc">
          {{ item.message || (item.count ? `共返回 ${item.count} 条结果` : '该模块已返回结果。') }}
        </div>
      </div>
    </div>
  </AppCard>
</template>

<style scoped>
.status-list {
  display: grid;
  gap: 12px;
}

.status-item {
  padding: 14px;
  border-radius: 16px;
}

.status-top {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  align-items: center;
}

.status-name {
  font-weight: 700;
}

.status-desc {
  margin-top: 10px;
  color: var(--text-subtle);
  line-height: 1.7;
  font-size: 13px;
}
</style>
