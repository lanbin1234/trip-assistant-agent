import type { ApiStatus, ModuleStatusMap } from '@/types/common'
import type { TravelPlan } from '@/types/trip'

export interface TripPlanRequest {
  origin: string
  destination: string
  departure_date: string
  days: number
  budget?: number | null
  preferences: string[]
  pace?: string | null
  hotel_location_preference?: string | null
  user_id?: string | null
  session_id?: string | null
}

export interface TripReplanRequest {
  session_id: string
  request_id: string
  instruction: string
}

export interface TripPlanDetailResponse {
  status: ApiStatus | string
  request_id: string
  session_id?: string | null
  recommended_plan_type: string
  recommended_reason: string
  plans: TravelPlan[]
  warnings: string[]
  errors: string[]
  module_status: ModuleStatusMap
}

export interface TripRequestHistoryItem {
  request_id: string
  session_id: string
  origin: string
  destination: string
  departure_date: string
  days: number
  budget?: number | null
  pace?: string | null
  hotel_location_preference?: string | null
  created_at?: string | null
}

export interface TripRequestHistoryResponse {
  status: ApiStatus | string
  session_id: string
  items: TripRequestHistoryItem[]
}

export interface TripExportResponse {
  status: ApiStatus | string
  request_id: string
  plan_id: string
  file_path: string
}
