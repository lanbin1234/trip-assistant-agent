import { ref } from 'vue'
import type { TripPlanDetailResponse } from '@/types/api'

const SESSION_KEY = 'trip-assistant:session-id'
const LATEST_RESULT_KEY = 'trip-assistant:latest-result'
const REQUEST_CACHE_PREFIX = 'trip-assistant:request:'

function canUseStorage(): boolean {
  return typeof window !== 'undefined' && typeof window.localStorage !== 'undefined'
}

export const sessionIdState = ref<string>(canUseStorage() ? window.localStorage.getItem(SESSION_KEY) || '' : '')

export function getSessionId(): string | null {
  if (!canUseStorage()) {
    return null
  }
  return window.localStorage.getItem(SESSION_KEY)
}

export function setSessionId(sessionId?: string | null): void {
  if (!canUseStorage()) {
    return
  }
  if (!sessionId) {
    window.localStorage.removeItem(SESSION_KEY)
    sessionIdState.value = ''
    return
  }
  window.localStorage.setItem(SESSION_KEY, sessionId)
  sessionIdState.value = sessionId
}

export function saveLatestResult(result: TripPlanDetailResponse): void {
  if (!canUseStorage()) {
    return
  }
  window.localStorage.setItem(LATEST_RESULT_KEY, JSON.stringify(result))
  cacheRequestResult(result)
}

export function getLatestResult(): TripPlanDetailResponse | null {
  if (!canUseStorage()) {
    return null
  }
  const raw = window.localStorage.getItem(LATEST_RESULT_KEY)
  if (!raw) {
    return null
  }
  try {
    return JSON.parse(raw) as TripPlanDetailResponse
  } catch {
    return null
  }
}

export function cacheRequestResult(result: TripPlanDetailResponse): void {
  if (!canUseStorage() || !result.request_id) {
    return
  }
  window.localStorage.setItem(`${REQUEST_CACHE_PREFIX}${result.request_id}`, JSON.stringify(result))
}

export function getCachedRequestResult(requestId: string): TripPlanDetailResponse | null {
  if (!canUseStorage()) {
    return null
  }
  const raw = window.localStorage.getItem(`${REQUEST_CACHE_PREFIX}${requestId}`)
  if (!raw) {
    return null
  }
  try {
    return JSON.parse(raw) as TripPlanDetailResponse
  } catch {
    return null
  }
}
