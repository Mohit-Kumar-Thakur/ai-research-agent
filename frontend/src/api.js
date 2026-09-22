import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000',
})

// Attach the JWT to every request once the user is logged in.
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

export const setToken = (token) => localStorage.setItem('token', token)
export const clearToken = () => localStorage.removeItem('token')
export const getToken = () => localStorage.getItem('token')

export const signup = (username, email, password) =>
  api.post('/signup', { username, email, password })

export const login = (username, password) => {
  // /login expects OAuth2 form encoding, not JSON.
  const form = new URLSearchParams()
  form.append('username', username)
  form.append('password', password)
  return api.post('/login', form)
}

export const startResearch = (query) => api.post('/research', { query })
export const fetchResult = (taskId) => api.get(`/result/${taskId}`)
export const fetchHistory = () => api.get('/history')
export const fetchMe = () => api.get('/me')

export default api
