import dayjs from 'dayjs'
import { reactive, ref } from 'vue'
import { createTripPlan } from '@/services/tripService'
import type { TripPlanDetailResponse, TripPlanRequest } from '@/types/api'
import { getSessionId, saveLatestResult, setSessionId } from '@/utils/session'

function createDefaultForm(): TripPlanRequest {
  return {
    origin: '',
    destination: '',
    departure_date: dayjs().add(7, 'day').format('YYYY-MM-DD'),
    days: 3,
    budget: null,
    preferences: ['历史人文'],
    pace: '综合',
    hotel_location_preference: '近地铁',
    session_id: getSessionId(),
  }
}

const examplePayload: TripPlanRequest = {
  origin: '广州',
  destination: '长沙',
  departure_date: dayjs().add(2, 'day').format('YYYY-MM-DD'),
  days: 2,
  budget: 2500,
  preferences: ['历史人文', '本地美食'],
  pace: '综合',
  hotel_location_preference: '核心商圈',
  session_id: getSessionId(),
}

export function useTripPlanner() {
  const formState = reactive<TripPlanRequest>(createDefaultForm())
  const loading = ref(false)

  function resetForm(): void {
    Object.assign(formState, createDefaultForm())
  }

  function fillExample(): void {
    Object.assign(formState, examplePayload, {
      session_id: getSessionId(),
    })
  }

  async function submitPlan(): Promise<TripPlanDetailResponse> {
    loading.value = true
    try {
      const payload: TripPlanRequest = {
        ...formState,
        session_id: getSessionId() || undefined,
        budget: formState.budget ?? undefined,
      }

      const result = await createTripPlan(payload)
      if (result.session_id) {
        setSessionId(result.session_id)
      }
      saveLatestResult(result)
      return result
    } finally {
      loading.value = false
    }
  }

  return {
    formState,
    loading,
    fillExample,
    resetForm,
    submitPlan,
  }
}
