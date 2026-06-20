<script setup lang="ts">
import { computed } from 'vue'
import { getModuleStatusMeta } from '@/utils/status'
import type { ModuleStatusCode } from '@/types/common'

const props = defineProps<{
  status: ModuleStatusCode
}>()

const meta = computed(() => getModuleStatusMeta(props.status))
</script>

<template>
  <a-tag :color="meta.color" class="status-tag">{{ meta.label }}</a-tag>
</template>

<style scoped>
.status-tag {
  margin-inline-end: 0;
  border-radius: 999px;
  padding-inline: 10px;
  font-weight: 600;
}
</style>
