<script setup lang="ts">
defineProps<{
  title: string
  subtitle?: string
}>()
</script>

<template>
  <div class="section-header">
    <div>
      <div class="section-header__title">{{ title }}</div>
      <div v-if="subtitle" class="section-header__subtitle">{{ subtitle }}</div>
    </div>
    <div v-if="$slots.extra" class="section-header__extra">
      <slot name="extra" />
    </div>
  </div>
</template>

<style scoped>
.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  margin-bottom: 14px;
}

.section-header__title {
  font-size: 20px;
  font-weight: 700;
}

.section-header__subtitle {
  margin-top: 6px;
  color: var(--text-subtle);
  font-size: 13px;
}
</style>
