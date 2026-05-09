import axios from 'axios'

const TOKEN_KEY = 'token'

const getToken = () => localStorage.getItem(TOKEN_KEY)

const clearAuth = () => {
  localStorage.removeItem(TOKEN_KEY)
  localStorage.removeItem('user')
}

const api = axios.create({
  baseURL: '/api',
  timeout: 10000
})

api.interceptors.request.use(
  (config) => {
    const token = getToken()
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response && error.response.status === 401) {
      clearAuth()
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

export default {
  login(data) {
    return api.post('/auth/login', data)
  },
  register(data) {
    return api.post('/auth/register', data)
  },
  getCurrentUser() {
    return api.get('/auth/me')
  },
  getCategories() {
    return api.get('/categories')
  },
  createCategory(data) {
    return api.post('/categories', data)
  },
  deleteCategory(id) {
    return api.delete(`/categories/${id}`)
  },
  getTransactions(params) {
    return api.get('/transactions', { params })
  },
  createTransaction(data) {
    return api.post('/transactions', data)
  },
  deleteTransaction(id) {
    return api.delete(`/transactions/${id}`)
  },
  getMonthlyStats() {
    return api.get('/stats/monthly')
  },
  getCategoryStats(params) {
    return api.get('/stats/categories', { params })
  },
  adminGetUsers(params) {
    return api.get('/admin/users', { params })
  },
  adminGetTransactions(params) {
    return api.get('/admin/transactions', { params })
  }
}
