import axios from 'axios'

const http = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api/v1',
  timeout: 420000,
})

http.interceptors.response.use(
  (response) => response,
  (error) => {
    if (axios.isAxiosError(error)) {
      const backendMessage =
        (error.response?.data as { error?: { message?: string } } | undefined)?.error?.message ||
        (error.response?.data as { detail?: string } | undefined)?.detail

      if (backendMessage) {
        return Promise.reject(new Error(backendMessage))
      }

      if (error.code === 'ECONNABORTED') {
        return Promise.reject(new Error('请求超时，请稍后再试'))
      }

      if (!error.response) {
        return Promise.reject(new Error('网络连接失败，请确认后端服务已启动'))
      }

      return Promise.reject(new Error(`请求失败（${error.response.status}）`))
    }

    return Promise.reject(new Error('发生未知错误'))
  },
)

export default http
