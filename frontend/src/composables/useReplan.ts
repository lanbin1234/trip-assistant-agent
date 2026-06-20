import { ref } from 'vue'
import { replanTrip } from '@/services/tripService'
import type { TripPlanDetailResponse } from '@/types/api'
import { saveLatestResult } from '@/utils/session'

export function useReplan() {
  const instruction = ref('')
  const loading = ref(false)

  async function submitReplan(sessionId: string, requestId: string): Promise<TripPlanDetailResponse> {
    loading.value = true
    try {
      const result = await replanTrip({
        session_id: sessionId,
        request_id: requestId,
        instruction: instruction.value,
      })
      saveLatestResult(result)
      instruction.value = ''
      return result
    } finally {
      loading.value = false
    }
  }

  return {
    instruction,
    loading,
    submitReplan,
  }
}
