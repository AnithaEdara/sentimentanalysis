import axios from 'axios'

// Vite exposes env vars via import.meta.env and requires the VITE_ prefix.
const base = import.meta.env.VITE_API_URL || 'http://localhost:5000'
const api = axios.create({ baseURL: base })

// Axios interceptor to attach token
api.interceptors.request.use((cfg) => {
	const token = localStorage.getItem('token')
	if (token) cfg.headers.Authorization = `Bearer ${token}`
	return cfg
})

export const predict = (message, username) => api.post('/predict', { message, username })
export const getHistory = () => api.get('/history')
export const getStats = () => api.get('/stats')
export const clearHistory = () => api.delete('/history')

// New endpoints
export const register = (username, password, role = 'customer') => api.post('/register', { username, password, role })
export const login = (username, password) => api.post('/login', { username, password })
export const getMyHistory = () => api.get('/my-history')
export const getMyStats = () => api.get('/my-stats')
export const getAdminDashboard = () => api.get('/admin-dashboard')
export const updateStatus = (id, status) => api.put(`/update-status/${id}`, { status })
export const replyToMessage = (id, reply) => api.put(`/reply/${id}`, { reply })

export default api
