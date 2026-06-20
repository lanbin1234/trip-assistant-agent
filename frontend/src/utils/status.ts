import type { ApiStatus, ModuleStatusCode, ModuleStatusItem, ModuleStatusMap } from '@/types/common'

const moduleNames: Record<string, string> = {
  transport: '交通',
  hotel: '酒店',
  poi: '景点',
  weather: '天气',
  food: '美食',
  route: '路线',
}

const moduleStatusMeta: Record<ModuleStatusCode, { label: string; color: string }> = {
  ok: { label: '已查到', color: 'success' },
  partial: { label: '部分覆盖', color: 'processing' },
  no_result: { label: '无结果', color: 'default' },
  unavailable: { label: '暂不可用', color: 'warning' },
  timeout: { label: '查询超时', color: 'processing' },
  failed: { label: '查询失败', color: 'error' },
}

const apiStatusLabels: Record<ApiStatus, string> = {
  success: '已生成',
  partial_success: '部分成功',
  need_clarification: '需要补充信息',
  insufficient_data: '数据不足',
  error: '发生错误',
}

export function getModuleName(key: string): string {
  return moduleNames[key] || key
}

export function getModuleStatusMeta(status: ModuleStatusCode) {
  return moduleStatusMeta[status]
}

export function getApiStatusLabel(status?: string): string {
  if (!status) {
    return '未知状态'
  }
  return apiStatusLabels[status as ApiStatus] || status
}

export function normalizeModuleStatuses(statusMap: ModuleStatusMap): Array<ModuleStatusItem & { key: string; label: string }> {
  const orderedKeys = ['transport', 'hotel', 'poi', 'weather', 'food', 'route']
  const keys = Array.from(new Set([...orderedKeys, ...Object.keys(statusMap)]))

  return keys
    .filter((key) => statusMap[key])
    .map((key) => ({
      key,
      label: getModuleName(key),
      ...statusMap[key],
    }))
}
