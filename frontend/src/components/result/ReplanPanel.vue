<script setup lang="ts">
const instruction = defineModel<string>({ required: true })

defineProps<{
  loading: boolean
}>()

const emit = defineEmits<{
  submit: []
}>()
</script>

<template>
  <div class="replan-panel glass-card">
    <div class="panel-title">继续调整这份计划</div>
    <div class="panel-desc">比如输入“更省钱一点”“酒店更靠景点”“多加一些本地美食”。</div>

    <a-textarea
      v-model:value="instruction"
      :rows="4"
      show-count
      :maxlength="120"
      placeholder="输入你希望继续调整的方向"
    />

    <a-button type="primary" block size="large" :loading="loading" :disabled="!instruction.trim()" @click="emit('submit')">
      基于当前结果重规划
    </a-button>
  </div>
</template>

<style scoped>
.replan-panel {
  display: grid;
  gap: 14px;
  padding: 20px;
  border-radius: var(--radius-card);
}

.panel-title {
  font-size: 18px;
  font-weight: 700;
}

.panel-desc {
  color: var(--text-subtle);
  line-height: 1.7;
  font-size: 13px;
}
</style>
