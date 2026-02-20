import axios from 'axios'

// Vite exposes env vars via import.meta.env and requires the VITE_ prefix.
const base = import.meta.env.VITE_API_URL || 'http://localhost:5000'
const api = axios.create({ baseURL: base })

export const predict = (message) => api.post('/predict', { message })
export const getHistory = () => api.get('/history')
export const getStats = () => api.get('/stats')
export const clearHistory = () => api.delete('/history')

export default api
