<script setup lang="ts">
defineProps<{
  rows?: number
}>()
</script>

<template>
  <div class="loading-block glass-card">
    <a-skeleton active :paragraph="{ rows: rows ?? 4 }" />
  </div>
</template>

<style scoped>
.loading-block {
  padding: 20px;
  border-radius: var(--radius-card);
}
</style>
