import { ref } from 'vue'
import { exportPlanPdf } from '@/services/tripService'

export function usePdfExport() {
  const exporting = ref(false)

  async function exportCurrentPlan(planId: string): Promise<string> {
    exporting.value = true
    try {
      const response = await exportPlanPdf(planId)
      const timestamp = Date.now()
      const baseUrl = import.meta.env.VITE_API_BASE_URL || '/api/v1'
      const apiOrigin = /^https?:\/\//i.test(baseUrl) ? baseUrl.replace(/\/api\/v1\/?$/, '') : window.location.origin
      const downloadUrl = /^https?:\/\//i.test(baseUrl)
        ? `${baseUrl.replace(/\/$/, '')}/trips/${planId}/export-pdf/download?t=${timestamp}`
        : `${apiOrigin}${baseUrl}/trips/${planId}/export-pdf/download?t=${timestamp}`

      const link = document.createElement('a')
      link.href = downloadUrl
      link.download = `${planId}-${timestamp}.pdf`
      link.rel = 'noopener'
      document.body.appendChild(link)
      link.click()
      link.remove()
      return response.file_path
    } finally {
      exporting.value = false
    }
  }

  return {
    exporting,
    exportCurrentPlan,
  }
}
