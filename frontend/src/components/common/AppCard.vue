<script setup lang="ts">
defineProps<{
  title?: string
  subtitle?: string
  compact?: boolean
}>()
</script>

<template>
  <div class="app-card glass-card" :class="{ compact }">
    <div v-if="title || subtitle" class="app-card__header">
      <div>
        <div v-if="title" class="app-card__title">{{ title }}</div>
        <div v-if="subtitle" class="app-card__subtitle">{{ subtitle }}</div>
      </div>
      <div v-if="$slots.extra" class="app-card__extra">
        <slot name="extra" />
      </div>
    </div>
    <div class="app-card__body">
      <slot />
    </div>
  </div>
</template>

<style scoped>
.app-card {
  border-radius: var(--radius-card);
  padding: 20px;
}

.app-card.compact {
  padding: 16px;
}

.app-card__header {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  align-items: flex-start;
  margin-bottom: 16px;
}

.app-card__title {
  font-size: 18px;
  font-weight: 700;
}

.app-card__subtitle {
  margin-top: 6px;
  color: var(--text-subtle);
  font-size: 13px;
}
</style>
