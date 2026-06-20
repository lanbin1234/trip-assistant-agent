<script setup lang="ts">
const budget = defineModel<number | null | undefined>({ required: true })
</script>

<template>
  <div class="budget-input subtle-card">
    <span class="budget-label">总预算</span>
    <a-input-number
      v-model:value="budget"
      :min="0"
      :step="100"
      style="width: 100%"
      placeholder="例如 2500"
    />
    <span class="budget-unit">元</span>
  </div>
</template>

<style scoped>
.budget-input {
  display: grid;
  grid-template-columns: auto 1fr auto;
  gap: 10px;
  align-items: center;
  padding: 8px 12px;
  border-radius: 14px;
}

.budget-label,
.budget-unit {
  color: var(--text-subtle);
  font-size: 13px;
  font-weight: 600;
}
</style>
