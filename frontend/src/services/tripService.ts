import http from '@/services/http'
import type {
  TripExportResponse,
  TripPlanDetailResponse,
  TripPlanRequest,
  TripReplanRequest,
  TripRequestHistoryResponse,
} from '@/types/api'

export async function createTripPlan(payload: TripPlanRequest): Promise<TripPlanDetailResponse> {
  const { data } = await http.post<TripPlanDetailResponse>('/trips/plan', payload)
  return data
}

export async function replanTrip(payload: TripReplanRequest): Promise<TripPlanDetailResponse> {
  const { data } = await http.post<TripPlanDetailResponse>('/trips/replan', payload)
  return data
}

export async function getPlanById(planId: string): Promise<TripPlanDetailResponse> {
  const { data } = await http.get<TripPlanDetailResponse>(`/trips/${planId}`)
  return data
}

export async function getRequestDetail(requestId: string): Promise<TripPlanDetailResponse> {
  const { data } = await http.get<TripPlanDetailResponse>(`/trips/requests/${requestId}`)
  return data
}

export async function getSessionRequests(sessionId: string, limit = 10): Promise<TripRequestHistoryResponse> {
  const { data } = await http.get<TripRequestHistoryResponse>(`/trips/sessions/${sessionId}/requests`, {
    params: { limit },
  })
  return data
}

export async function exportPlanPdf(planId: string): Promise<TripExportResponse> {
  const { data } = await http.post<TripExportResponse>(`/trips/${planId}/export-pdf`)
  return data
}
