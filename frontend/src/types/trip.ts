export interface GeoPoint {
  longitude: number
  latitude: number
}

export interface PriceInfo {
  amount?: number | null
  currency: string
  description?: string | null
}

export interface BasePlace {
  name: string
  address?: string | null
  location?: GeoPoint | null
  description?: string | null
  rating?: number | null
  images: string[]
  source?: string | null
}

export interface PoiInfo extends BasePlace {
  visit_duration_hours?: number | null
  opening_hours?: string | null
  ticket_price?: PriceInfo | null
  category?: string | null
  tags: string[]
}

export interface HotelInfo extends BasePlace {
  price_per_night?: PriceInfo | null
  star_rating?: string | null
  distance_to_station?: number | null
  distance_to_core_area?: number | null
  hotel_tags: string[]
}

export interface FoodInfo extends BasePlace {
  avg_price_per_person?: PriceInfo | null
  food_type?: string | null
  recommended_dishes: string[]
  business_hours?: string | null
}

export interface TransportOption {
  transport_type: string
  from_name: string
  to_name: string
  departure_time?: string | null
  arrival_time?: string | null
  duration_minutes?: number | null
  price?: PriceInfo | null
  transfer_count?: number | null
  train_code?: string | null
  summary?: string | null
}

export interface RouteStep {
  from_place: string
  to_place: string
  transport_mode?: string | null
  duration_minutes?: number | null
  distance_meters?: number | null
  instruction?: string | null
}

export interface VisitOrderItem {
  order: number
  poi: PoiInfo
  arrival_time?: string | null
  leave_time?: string | null
  stay_duration_minutes?: number | null
  notes?: string | null
}

export interface DailyPlan {
  day_index: number
  date: string
  theme?: string | null
  day_summary?: string | null
  area_hint?: string | null
  hotel?: HotelInfo | null
  pois: PoiInfo[]
  visit_order: VisitOrderItem[]
  route_steps: RouteStep[]
  food_recommendations: FoodInfo[]
  morning_plan: string[]
  afternoon_plan: string[]
  evening_plan: string[]
  meal_plan: string[]
  transport_advice?: string | null
  weather_summary?: string | null
  tips: string[]
  estimated_cost?: number | null
}

export interface TravelPlan {
  plan_id: string
  plan_type: string
  summary?: string | null
  highlights: string[]
  origin: string
  destination: string
  departure_date: string
  days: number
  budget?: number | null
  preferences: string[]
  pace?: string | null
  hotel_preference?: string | null
  transport_option?: TransportOption | null
  hotel_options: HotelInfo[]
  food_options: FoodInfo[]
  daily_plans: DailyPlan[]
  weather_info?: string | null
  total_estimated_cost?: number | null
  recommend_reason?: string | null
}
