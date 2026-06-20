<script setup lang="ts">
import { message } from 'ant-design-vue'
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import EmptyState from '@/components/common/EmptyState.vue'
import LoadingBlock from '@/components/common/LoadingBlock.vue'
import SectionHeader from '@/components/common/SectionHeader.vue'
import RequestHistoryList from '@/components/history/RequestHistoryList.vue'
import { useRequestHistory } from '@/composables/useRequestHistory'
import { getSessionId } from '@/utils/session'

const router = useRouter()
const { items, loading, errorMessage, loadHistory } = useRequestHistory()

async function handleOpen(requestId: string): Promise<void> {
  await router.push({
    name: 'result',
    params: {
      requestId,
    },
  })
}

onMounted(async () => {
  if (!getSessionId()) {
    message.info('当前还没有 session_id，先去首页生成一份计划吧。')
    return
  }
  await loadHistory()
})
</script>

<template>
  <div class="section-block">
    <SectionHeader title="历史请求" subtitle="这里会展示当前会话下已经生成过的旅游规划请求。" />

    <LoadingBlock v-if="loading" :rows="5" />

    <a-alert v-else-if="errorMessage" type="error" show-icon :message="errorMessage" />

    <EmptyState
      v-else-if="!getSessionId()"
      title="还没有可用会话"
      description="先去首页生成一份计划，系统会自动为你创建当前会话。"
    />

    <RequestHistoryList v-else :items="items" @open="handleOpen" />
  </div>
</template>
