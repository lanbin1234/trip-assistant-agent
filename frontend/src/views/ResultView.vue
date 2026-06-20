<script setup lang="ts">
import { DownloadOutlined, HistoryOutlined } from '@ant-design/icons-vue'
import { message } from 'ant-design-vue'
import { computed, onMounted, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import AppCard from '@/components/common/AppCard.vue'
import EmptyState from '@/components/common/EmptyState.vue'
import LoadingBlock from '@/components/common/LoadingBlock.vue'
import SectionHeader from '@/components/common/SectionHeader.vue'
import RequestHistoryList from '@/components/history/RequestHistoryList.vue'
import DailyPlanTimeline from '@/components/result/DailyPlanTimeline.vue'
import HotelSummaryCard from '@/components/result/HotelSummaryCard.vue'
import PlanSummaryCard from '@/components/result/PlanSummaryCard.vue'
import PoiSummaryCard from '@/components/result/PoiSummaryCard.vue'
import ReplanPanel from '@/components/result/ReplanPanel.vue'
import TransportSummaryCard from '@/components/result/TransportSummaryCard.vue'
import WeatherSummaryCard from '@/components/result/WeatherSummaryCard.vue'
import { usePdfExport } from '@/composables/usePdfExport'
import { useReplan } from '@/composables/useReplan'
import { useRequestHistory } from '@/composables/useRequestHistory'
import { useTripResult } from '@/composables/useTripResult'

const router = useRouter()
const route = useRoute()

const { currentResult, selectedPlan, loading, errorMessage, hasResult, loadResult, setResult } = useTripResult()
const { instruction, loading: replanLoading, submitReplan } = useReplan()
const { items: historyItems, loading: historyLoading, errorMessage: historyError, loadHistory } = useRequestHistory()
const { exporting, exportCurrentPlan } = usePdfExport()

const requestId = computed(() => (typeof route.params.requestId === 'string' ? route.params.requestId : undefined))
const currentSessionId = computed(() => currentResult.value?.session_id || '')

const emptyPlanMessage = computed(() => {
  const status = currentResult.value?.status
  if (status === 'need_clarification') {
    return '这次信息还不够完整，建议补充出发时间、预算或偏好后再生成。'
  }
  if (status === 'insufficient_data') {
    return '这次没有查到足够的数据来组成完整计划，可以调整目的地、日期或要求后再试一次。'
  }
  return '这次没有生成完整计划，你可以直接重新调整要求后再试。'
})

async function refreshHistory(): Promise<void> {
  if (currentSessionId.value) {
    await loadHistory(currentSessionId.value)
  }
}

async function loadPage(): Promise<void> {
  const result = await loadResult(requestId.value)
  if (result?.session_id) {
    await loadHistory(result.session_id)
  }
}

async function handleReplan(): Promise<void> {
  if (!currentSessionId.value || !currentResult.value?.request_id) {
    message.error('当前结果缺少重新生成所需的会话信息')
    return
  }

  try {
    const result = await submitReplan(currentSessionId.value, currentResult.value.request_id)
    setResult(result)
    await router.replace({
      name: 'result',
      params: {
        requestId: result.request_id,
      },
    })
    await loadHistory(result.session_id || currentSessionId.value)
    message.success('已根据你的新要求重新生成计划')
  } catch (error) {
    message.error(error instanceof Error ? error.message : '重新生成失败')
  }
}

async function handleExport(): Promise<void> {
  if (!selectedPlan.value) {
    message.warning('当前没有可导出的计划')
    return
  }

  try {
    await exportCurrentPlan(selectedPlan.value.plan_id)
    message.success('PDF 已开始下载')
  } catch (error) {
    message.error(error instanceof Error ? error.message : 'PDF 导出失败')
  }
}

async function handleOpenHistory(requestIdToOpen: string): Promise<void> {
  await router.push({
    name: 'result',
    params: {
      requestId: requestIdToOpen,
    },
  })
}

watch(
  () => route.params.requestId,
  async () => {
    await loadPage()
  },
)

onMounted(async () => {
  await loadPage()
})
</script>

<template>
  <div class="result-page">
    <LoadingBlock v-if="loading" :rows="6" />

    <template v-else>
      <a-alert v-if="errorMessage" type="error" show-icon :message="errorMessage" />

      <EmptyState
        v-else-if="!hasResult"
        title="暂时还没有可展示的结果"
        description="先回到首页生成一份旅行计划，我们再继续往下看。"
      />

      <template v-else-if="currentResult && selectedPlan">
        <div class="result-main">
          <div class="result-content">
            <SectionHeader title="旅行计划" subtitle="这是一份可以直接查看和导出的行程安排。">
              <template #extra>
                <a-space wrap>
                  <a-button @click="refreshHistory">
                    <HistoryOutlined />
                    刷新历史
                  </a-button>
                  <a-button type="primary" :loading="exporting" @click="handleExport">
                    <DownloadOutlined />
                    导出 PDF
                  </a-button>
                </a-space>
              </template>
            </SectionHeader>

            <PlanSummaryCard :result="currentResult" :plan="selectedPlan" />

            <div class="summary-grid">
              <TransportSummaryCard :transport="selectedPlan.transport_option" />
              <HotelSummaryCard :hotels="selectedPlan.hotel_options" />
              <PoiSummaryCard :daily-plans="selectedPlan.daily_plans" />
              <WeatherSummaryCard :weather-info="selectedPlan.weather_info" />
            </div>

            <div class="section-block">
              <SectionHeader title="每日安排" subtitle="按天查看重点景点、时间分配和出行提醒。" />
              <DailyPlanTimeline :daily-plans="selectedPlan.daily_plans" />
            </div>
          </div>

          <div class="result-side">
            <ReplanPanel v-model="instruction" :loading="replanLoading" @submit="handleReplan" />

            <AppCard title="本次会话历史" subtitle="可以切换回之前生成过的版本继续查看。">
              <LoadingBlock v-if="historyLoading" :rows="4" />
              <a-alert v-else-if="historyError" type="error" show-icon :message="historyError" />
              <RequestHistoryList v-else :items="historyItems" @open="handleOpenHistory" />
            </AppCard>
          </div>
        </div>
      </template>

      <template v-else-if="currentResult && !selectedPlan">
        <div class="result-main">
          <div class="result-content">
            <SectionHeader title="本次结果" subtitle="目前还没有形成可直接使用的完整计划。" />

            <EmptyState title="这次没有生成完整旅行计划" :description="emptyPlanMessage" />

            <AppCard
              v-if="currentResult.warnings.length > 0 || currentResult.errors.length > 0"
              title="补充说明"
            >
              <div v-if="currentResult.warnings.length > 0" class="feedback-block">
                <div class="feedback-title">提示</div>
                <ul class="feedback-list">
                  <li v-for="item in currentResult.warnings" :key="item">{{ item }}</li>
                </ul>
              </div>
              <div v-if="currentResult.errors.length > 0" class="feedback-block">
                <div class="feedback-title">问题</div>
                <ul class="feedback-list">
                  <li v-for="item in currentResult.errors" :key="item">{{ item }}</li>
                </ul>
              </div>
            </AppCard>
          </div>

          <div class="result-side">
            <ReplanPanel v-model="instruction" :loading="replanLoading" @submit="handleReplan" />

            <AppCard title="本次会话历史" subtitle="你也可以切换看看之前生成过的结果。">
              <LoadingBlock v-if="historyLoading" :rows="4" />
              <a-alert v-else-if="historyError" type="error" show-icon :message="historyError" />
              <RequestHistoryList v-else :items="historyItems" @open="handleOpenHistory" />
            </AppCard>
          </div>
        </div>
      </template>
    </template>
  </div>
</template>

<style scoped>
.result-page {
  display: grid;
  gap: 18px;
}

.result-main {
  display: grid;
  grid-template-columns: minmax(0, 1.35fr) minmax(320px, 0.65fr);
  gap: 22px;
}

.result-content,
.result-side {
  display: grid;
  gap: 18px;
  align-content: start;
}

.summary-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14px;
}

.feedback-block + .feedback-block {
  margin-top: 16px;
}

.feedback-title {
  font-weight: 700;
  margin-bottom: 8px;
}

.feedback-list {
  margin: 0;
  padding-left: 18px;
  color: var(--text-subtle);
  line-height: 1.8;
}

@media (max-width: 1120px) {
  .result-main,
  .summary-grid {
    grid-template-columns: 1fr;
  }
}
</style>
