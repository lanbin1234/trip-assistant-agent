export type ModuleStatusCode = 'ok' | 'partial' | 'no_result' | 'unavailable' | 'timeout' | 'failed'

export type ApiStatus = 'success' | 'partial_success' | 'need_clarification' | 'insufficient_data' | 'error'

export interface ModuleStatusItem {
  status: ModuleStatusCode
  message?: string
  count?: number
  [key: string]: unknown
}

export type ModuleStatusMap = Record<string, ModuleStatusItem>
