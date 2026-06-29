import axios from 'axios'

const API_BASE_URL = ''

const api = axios.create({
  baseURL: API_BASE_URL,
})

// Add token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

export const authAPI = {
  signup: (email: string, password: string) =>
    api.post('/api/auth/signup', { email, password }),
  login: (email: string, password: string) =>
    api.post('/api/auth/login', { email, password }),
}

export const awsAPI = {
  getRegions: () => api.get('/api/regions'),
  analyzeResources: (region: string) =>
    api.post('/api/analyze', { region }),
  getHistory: () => api.get('/api/history'),
  getAnalysis: (analysisId: number) => api.get(`/api/analysis/${analysisId}`),
}

export default api
