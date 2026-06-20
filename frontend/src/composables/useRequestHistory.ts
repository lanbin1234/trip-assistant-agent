import { ref } from 'vue'
import { getSessionRequests } from '@/services/tripService'
import type { TripRequestHistoryItem } from '@/types/api'
import { getSessionId } from '@/utils/session'

export function useRequestHistory() {
  const items = ref<TripRequestHistoryItem[]>([])
  const loading = ref(false)
  const errorMessage = ref('')

  async function loadHistory(sessionId = getSessionId(), limit = 10): Promise<void> {
    if (!sessionId) {
      items.value = []
      errorMessage.value = ''
      return
    }

    loading.value = true
    errorMessage.value = ''
    try {
      const response = await getSessionRequests(sessionId, limit)
      items.value = response.items
    } catch (error) {
      items.value = []
      errorMessage.value = error instanceof Error ? error.message : '历史记录加载失败'
    } finally {
      loading.value = false
    }
  }

  return {
    items,
    loading,
    errorMessage,
    loadHistory,
  }
}
