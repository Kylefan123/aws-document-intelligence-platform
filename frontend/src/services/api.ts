import axios from 'axios'
import type { AuthToken, DocumentDetail, DocumentListItem, DocumentStats } from '../types'

const BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

const api = axios.create({ baseURL: `${BASE_URL}/api/v1` })

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

api.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401) {
      localStorage.removeItem('access_token')
      window.location.href = '/login'
    }
    return Promise.reject(err)
  }
)

// ─── Auth ────────────────────────────────────────────────────────────────────
export const authApi = {
  register: (data: { email: string; full_name: string; password: string }) =>
    api.post<AuthToken>('/auth/register', data).then((r) => r.data),

  login: (data: { email: string; password: string }) =>
    api.post<AuthToken>('/auth/login', data).then((r) => r.data),

  me: () => api.get('/auth/me').then((r) => r.data),
}

// ─── Documents ───────────────────────────────────────────────────────────────
export const documentsApi = {
  upload: (file: File, onProgress?: (pct: number) => void) => {
    const form = new FormData()
    form.append('file', file)
    return api.post<{ id: number; original_filename: string; status: string; message: string }>(
      '/documents/upload',
      form,
      {
        headers: { 'Content-Type': 'multipart/form-data' },
        onUploadProgress: (e) => {
          if (onProgress && e.total) onProgress(Math.round((e.loaded / e.total) * 100))
        },
      }
    ).then((r) => r.data)
  },

  list: (params?: { skip?: number; limit?: number; status?: string }) =>
    api.get<DocumentListItem[]>('/documents/', { params }).then((r) => r.data),

  get: (id: number) => api.get<DocumentDetail>(`/documents/${id}`).then((r) => r.data),

  stats: () => api.get<DocumentStats>('/documents/stats').then((r) => r.data),

  downloadUrl: (id: number) =>
    api.get<{ url: string; expires_in: number }>(`/documents/${id}/download-url`).then((r) => r.data),

  delete: (id: number) => api.delete(`/documents/${id}`),
}

export default api
