<script setup lang="ts">
const selected = defineModel<string[]>({ required: true })

defineProps<{
  options: string[]
}>()
</script>

<template>
  <a-checkbox-group v-model:value="selected" class="preference-grid">
    <a-checkbox v-for="option in options" :key="option" :value="option">
      {{ option }}
    </a-checkbox>
  </a-checkbox-group>
</template>

<style scoped>
.preference-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px 16px;
}

@media (max-width: 640px) {
  .preference-grid {
    grid-template-columns: 1fr;
  }
}
</style>
