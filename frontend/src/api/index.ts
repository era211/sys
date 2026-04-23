import axios from 'axios'
import type {
  User, Token, LoginForm, DashboardStats,
  Laboratory, Device, Reservation, Experiment,
  Attendance, Maintenance, Notification
} from '../types'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000
})

api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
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
    if (error.response?.status === 401) {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

export const authApi = {
  login: (data: LoginForm) => 
    api.post<Token>('/auth/login', new URLSearchParams({
      username: data.username,
      password: data.password
    }), {
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
    }),
  
  getCurrentUser: () => 
    api.get<User>('/auth/me'),
  
  register: (data: any) => 
    api.post<User>('/auth/register', data),
  
  changePassword: (oldPassword: string, newPassword: string) =>
    api.put('/auth/me/change-password', {
      old_password: oldPassword,
      new_password: newPassword
    })
}

export const userApi = {
  getUsers: (params?: { skip?: number; limit?: number; role?: string; is_active?: boolean }) => 
    api.get<User[]>('/users/', { params }),
  
  getUser: (id: number) => 
    api.get<User>(`/users/${id}`),
  
  createUser: (data: any) => 
    api.post<User>('/users/', data),
  
  updateUser: (id: number, data: any) => 
    api.put<User>(`/users/${id}`, data),
  
  deleteUser: (id: number) => 
    api.delete(`/users/${id}`)
}

export const labApi = {
  getLaboratories: (params?: { skip?: number; limit?: number; status?: string }) => 
    api.get<Laboratory[]>('/laboratories/', { params }),
  
  getLaboratory: (id: number) => 
    api.get<Laboratory>(`/laboratories/${id}`),
  
  createLaboratory: (data: any) => 
    api.post<Laboratory>('/laboratories/', data),
  
  updateLaboratory: (id: number, data: any) => 
    api.put<Laboratory>(`/laboratories/${id}`, data),
  
  deleteLaboratory: (id: number) => 
    api.delete(`/laboratories/${id}`)
}

export const deviceApi = {
  getDevices: (params?: { skip?: number; limit?: number; status?: string; type?: string; laboratory_id?: number }) => 
    api.get<Device[]>('/devices/', { params }),
  
  getDevice: (id: number) => 
    api.get<Device>(`/devices/${id}`),
  
  createDevice: (data: any) => 
    api.post<Device>('/devices/', data),
  
  updateDevice: (id: number, data: any) => 
    api.put<Device>(`/devices/${id}`, data),
  
  deleteDevice: (id: number) => 
    api.delete(`/devices/${id}`)
}

export const reservationApi = {
  getReservations: (params?: { skip?: number; limit?: number; status?: string; user_id?: number; laboratory_id?: number }) => 
    api.get<Reservation[]>('/reservations/', { params }),
  
  getMyReservations: (params?: { skip?: number; limit?: number; status?: string }) => 
    api.get<Reservation[]>('/reservations/my', { params }),
  
  getReservation: (id: number) => 
    api.get<Reservation>(`/reservations/${id}`),
  
  createReservation: (data: any) => 
    api.post<Reservation>('/reservations/', data),
  
  updateReservation: (id: number, data: any) => 
    api.put<Reservation>(`/reservations/${id}`, data),
  
  deleteReservation: (id: number) => 
    api.delete(`/reservations/${id}`)
}

export const experimentApi = {
  getExperiments: (params?: { skip?: number; limit?: number; status?: string; user_id?: number; laboratory_id?: number }) => 
    api.get<Experiment[]>('/experiments/', { params }),
  
  getMyExperiments: (params?: { skip?: number; limit?: number; status?: string }) => 
    api.get<Experiment[]>('/experiments/my', { params }),
  
  getExperiment: (id: number) => 
    api.get<Experiment>(`/experiments/${id}`),
  
  createExperiment: (data: any) => 
    api.post<Experiment>('/experiments/', data),
  
  updateExperiment: (id: number, data: any) => 
    api.put<Experiment>(`/experiments/${id}`, data),
  
  deleteExperiment: (id: number) => 
    api.delete(`/experiments/${id}`)
}

export const attendanceApi = {
  getAttendances: (params?: { skip?: number; limit?: number; user_id?: number; date_from?: string; date_to?: string }) => 
    api.get<Attendance[]>('/attendances/', { params }),
  
  getMyAttendances: (params?: { skip?: number; limit?: number; date_from?: string; date_to?: string }) => 
    api.get<Attendance[]>('/attendances/my', { params }),
  
  getTodayAttendance: () => 
    api.get<Attendance>('/attendances/today'),
  
  checkIn: () => 
    api.post<Attendance>('/attendances/check-in'),
  
  checkOut: () => 
    api.post<Attendance>('/attendances/check-out'),
  
  getAttendance: (id: number) => 
    api.get<Attendance>(`/attendances/${id}`)
}

export const maintenanceApi = {
  getMaintenances: (params?: { skip?: number; limit?: number; status?: string; type?: string; device_id?: number }) => 
    api.get<Maintenance[]>('/maintenances/', { params }),
  
  getMaintenance: (id: number) => 
    api.get<Maintenance>(`/maintenances/${id}`),
  
  createMaintenance: (data: any) => 
    api.post<Maintenance>('/maintenances/', data),
  
  updateMaintenance: (id: number, data: any) => 
    api.put<Maintenance>(`/maintenances/${id}`, data),
  
  deleteMaintenance: (id: number) => 
    api.delete(`/maintenances/${id}`)
}

export const notificationApi = {
  getNotifications: (params?: { skip?: number; limit?: number; is_read?: boolean; type?: string }) => 
    api.get<Notification[]>('/notifications/', { params }),
  
  getUnreadCount: () => 
    api.get<{ count: number }>('/notifications/unread-count'),
  
  getNotification: (id: number) => 
    api.get<Notification>(`/notifications/${id}`),
  
  markAsRead: (id: number) => 
    api.put<Notification>(`/notifications/${id}/read`),
  
  markAllAsRead: () => 
    api.put('/notifications/read-all'),
  
  deleteNotification: (id: number) => 
    api.delete(`/notifications/${id}`)
}

export const dashboardApi = {
  getStats: () => 
    api.get<DashboardStats>('/dashboard/stats'),
  
  getRecentActivities: (limit?: number) => 
    api.get('/dashboard/recent-activities', { params: { limit } }),
  
  getMonthlyStats: () => 
    api.get('/dashboard/monthly-stats'),
  
  getDeviceDistribution: () => 
    api.get('/dashboard/device-distribution')
}

export default api