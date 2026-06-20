<script setup lang="ts">
defineProps<{
  title: string
  description?: string
}>()
</script>

<template>
  <div class="empty-state subtle-card">
    <a-empty>
      <template #description>
        <div class="empty-state__title">{{ title }}</div>
        <div v-if="description" class="empty-state__desc">{{ description }}</div>
      </template>
    </a-empty>
  </div>
</template>

<style scoped>
.empty-state {
  padding: 12px;
  border-radius: var(--radius-card);
}

.empty-state__title {
  color: var(--text-main);
  font-weight: 600;
}

.empty-state__desc {
  margin-top: 6px;
  color: var(--text-subtle);
  font-size: 13px;
}
</style>
