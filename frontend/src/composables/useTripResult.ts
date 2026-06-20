import { computed, ref } from 'vue'
import { getRequestDetail } from '@/services/tripService'
import type { TripPlanDetailResponse } from '@/types/api'
import type { TravelPlan } from '@/types/trip'
import { getCachedRequestResult, getLatestResult, saveLatestResult } from '@/utils/session'

const currentResult = ref<TripPlanDetailResponse | null>(getLatestResult())
const loading = ref(false)
const errorMessage = ref('')

function applyResult(result: TripPlanDetailResponse): TripPlanDetailResponse {
  const cached = getCachedRequestResult(result.request_id)
  const merged: TripPlanDetailResponse =
    cached && Object.keys(result.module_status || {}).length === 0 && Object.keys(cached.module_status || {}).length > 0
      ? { ...result, module_status: cached.module_status }
      : result

  currentResult.value = merged
  saveLatestResult(merged)
  return merged
}

export function useTripResult() {
  const selectedPlan = computed<TravelPlan | null>(() => {
    const plans = currentResult.value?.plans || []
    if (plans.length === 0) {
      return null
    }
    return plans[0] || null
  })

  const hasResult = computed(() => Boolean(currentResult.value))

  async function loadResult(requestId?: string): Promise<TripPlanDetailResponse | null> {
    if (!requestId) {
      if (currentResult.value) {
        return currentResult.value
      }
      errorMessage.value = '当前没有可展示的旅游计划，请先返回首页生成方案。'
      return null
    }

    const cached = getCachedRequestResult(requestId)
    if (cached) {
      errorMessage.value = ''
      return applyResult(cached)
    }

    loading.value = true
    errorMessage.value = ''
    try {
      const result = await getRequestDetail(requestId)
      return applyResult(result)
    } catch (error) {
      errorMessage.value = error instanceof Error ? error.message : '结果加载失败'
      return null
    } finally {
      loading.value = false
    }
  }

  function setResult(result: TripPlanDetailResponse): void {
    errorMessage.value = ''
    applyResult(result)
  }

  return {
    currentResult,
    selectedPlan,
    loading,
    errorMessage,
    hasResult,
    loadResult,
    setResult,
  }
}
