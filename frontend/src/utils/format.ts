import dayjs from 'dayjs'
import type { PriceInfo } from '@/types/trip'

export function normalizeDisplayText(value?: string | null, fallback = '待补充'): string {
  if (!value) {
    return fallback
  }

  let text = value.trim()
  if (!text) {
    return fallback
  }

  const replacements: Array<[string | RegExp, string]> = [
    [/不要再塞/g, '不建议再安排'],
    [/建议预留更完整的停留时间/g, '建议预留更充足的停留时间'],
    [/交通方式待补充/g, '交通方式待确认'],
    [/暂未提供/g, '未提供'],
    [/暂无提供/g, '未提供'],
    [/按真实交通结果完成出发与抵达/g, '根据车次时间完成出发和抵达'],
    [/当前未查到可确认景点，上午以自由活动或休整为主/g, '上午以自由活动、休整或周边散步为主'],
    [/当前未查到可确认景点，下午不展示具体景点安排/g, '下午不额外安排固定景点，可按实际状态自由调整'],
    [/当前未查到可确认景点/g, '暂未安排具体景点'],
    [/按真实交通结果/g, '按当前交通安排'],
    [/自由活动与机动安排/g, '自由活动与弹性时间'],
    [/交通接驳与机动安排/g, '交通接驳与弹性时间'],
    [/机动安排/g, '弹性时间'],
    [/灵活机动安排/g, '灵活安排'],
  ]

  for (const [pattern, replacement] of replacements) {
    text = text.replace(pattern as never, replacement)
  }

  text = text.replace(/^[；;，,、。:\-·\s]+/, '')
  text = text.replace(/[；;，,、。:\-·\s]+$/g, '')
  text = text.replace(/\s+/g, ' ')
  text = text.replace(/\s*([，。；：])/g, '$1')
  text = text.replace(/([，。；：])\s*/g, '$1')
  text = text.replace(/(。|；|!|！|\?|？){2,}/g, '。')
  text = text.replace(/；。/g, '。').replace(/。；/g, '。')
  text = text.replace(/，，/g, '，').replace(/；；/g, '；').replace(/。。/g, '。')
  text = text.trim()

  return text || fallback
}

export function formatDate(date?: string | null, template = 'YYYY-MM-DD'): string {
  if (!date) {
    return '待补充'
  }
  const parsed = dayjs(date)
  return parsed.isValid() ? parsed.format(template) : date
}

export function formatDateTime(date?: string | null): string {
  if (!date) {
    return '待补充'
  }
  const parsed = dayjs(date)
  return parsed.isValid() ? parsed.format('YYYY-MM-DD HH:mm') : date
}

export function formatCurrency(value?: number | null, currency = 'CNY'): string {
  if (value === null || value === undefined || Number.isNaN(value)) {
    return '待补充'
  }
  if (currency === 'CNY') {
    return `¥${value.toFixed(0)}`
  }
  return `${value.toFixed(0)} ${currency}`
}

export function formatPrice(price?: PriceInfo | null): string {
  if (!price) {
    return '待补充'
  }
  if (price.amount !== null && price.amount !== undefined && !Number.isNaN(price.amount)) {
    const base = formatCurrency(price.amount, price.currency)
    return price.description ? `${base}（${normalizeDisplayText(price.description, '')}）` : base
  }
  if (price.description) {
    return normalizeDisplayText(price.description)
  }
  return formatCurrency(price.amount, price.currency)
}

export function formatDurationMinutes(value?: number | null): string {
  if (value === null || value === undefined) {
    return '待补充'
  }
  const hours = Math.floor(value / 60)
  const minutes = value % 60
  if (hours <= 0) {
    return `${minutes} 分钟`
  }
  if (minutes === 0) {
    return `${hours} 小时`
  }
  return `${hours} 小时 ${minutes} 分钟`
}

export function compactText(value?: string | null, fallback = '未提供'): string {
  return normalizeDisplayText(value, fallback)
}

export function joinAsSentence(items?: string[] | null, fallback = '未提供'): string {
  if (!items || items.length === 0) {
    return fallback
  }

  const cleaned = items
    .map((item) => normalizeDisplayText(item, ''))
    .map((item) => item.replace(/[；;，,、。:\-·\s]+$/g, '').trim())
    .filter((item) => item.length > 0)

  if (cleaned.length === 0) {
    return fallback
  }

  return cleaned.join('；')
}
