import axios from 'axios'
import type {
  User, Token, LoginForm, DashboardStats,
  Laboratory, Device, Reservation, Experiment,
  Attendance, Maintenance, Notification,
  LabProfile, Teacher, ResearchDirection, ResearchAchievement,
  LabMember, TeamActivity, Server, ServerResource, ComputeTask,
  UsageRecord, UsageStats, WorkStation,
  DailyAttendanceStats, UserAttendanceStats, WorkStationUsageStats,
  FinanceCategory, FinanceCategoryCreate, FinanceCategoryUpdate,
  FinanceRecord, FinanceRecordCreate, FinanceRecordUpdate,
  FinanceOperationLog, FinanceStats, FinanceCategoryStats,
  FinanceMonthlyStats, FinanceDailyStats,
  Paper, PaperCreate, PaperUpdate, PaperFile, PaperStats,
  ConferenceDDL, ConferenceDDLCreate, NotificationWithConferenceDDL, NotificationTypesResponse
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

export const workstationApi = {
  getWorkstations: (params?: { skip?: number; limit?: number; status?: string; is_active?: boolean }) => 
    api.get<WorkStation[]>('/workstations/', { params }),
  
  getAvailableWorkstations: () => 
    api.get<WorkStation[]>('/workstations/available'),
  
  getWorkstationsStatus: () => 
    api.get('/workstations/status'),
  
  getWorkstation: (id: number) => 
    api.get<WorkStation>(`/workstations/${id}`),
  
  createWorkstation: (data: any) => 
    api.post<WorkStation>('/workstations/', data),
  
  updateWorkstation: (id: number, data: any) => 
    api.put<WorkStation>(`/workstations/${id}`, data),
  
  deleteWorkstation: (id: number) => 
    api.delete(`/workstations/${id}`),
  
  initDefaultWorkstations: () => 
    api.post('/workstations/init-default'),
  
  getUsageStats: (params?: { date_from?: string; date_to?: string }) => 
    api.get<WorkStationUsageStats[]>('/workstations/stats/usage', { params })
}

export const attendanceApi = {
  getAttendances: (params?: { skip?: number; limit?: number; user_id?: number; date_from?: string; date_to?: string }) => 
    api.get<Attendance[]>('/attendances/', { params }),
  
  getMyAttendances: (params?: { skip?: number; limit?: number; date_from?: string; date_to?: string }) => 
    api.get<Attendance[]>('/attendances/my', { params }),
  
  getTodayAttendance: () => 
    api.get<Attendance>('/attendances/today'),
  
  getCurrentStatus: () => 
    api.get('/attendances/current-status'),
  
  checkIn: (data?: { workstation_id?: number }) => 
    api.post<Attendance>('/attendances/check-in', data || {}),
  
  checkOut: () => 
    api.post<Attendance>('/attendances/check-out'),
  
  forceCheckOut: (userId: number) => 
    api.post(`/attendances/force-check-out/${userId}`),
  
  bindWorkstation: (workstationId: number) => 
    api.post(`/attendances/bind-workstation/${workstationId}`),
  
  unbindWorkstation: () => 
    api.post('/attendances/unbind-workstation'),
  
  getDailyStats: (params?: { date_from?: string; date_to?: string }) => 
    api.get<DailyAttendanceStats[]>('/attendances/stats/daily', { params }),
  
  getUserStats: (params?: { date_from?: string; date_to?: string }) => 
    api.get<UserAttendanceStats[]>('/attendances/stats/by-user', { params }),
  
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
  getNotifications: (params?: { 
    skip?: number; 
    limit?: number; 
    is_read?: boolean; 
    type?: string;
    source?: string;
    sort_by?: string;
    sort_order?: string;
    keyword?: string;
    date_from?: string;
    date_to?: string;
  }) => 
    api.get<Notification[]>('/notifications/', { params }),
  
  getUnreadCount: () => 
    api.get<{ count: number }>('/notifications/unread-count'),
  
  getNotificationTypes: () => 
    api.get<NotificationTypesResponse>('/notifications/types'),
  
  getNotification: (id: number) => 
    api.get<NotificationWithConferenceDDL>(`/notifications/${id}`),
  
  createNotification: (data: { 
    title: string; 
    content?: string; 
    type?: string;
    source?: string;
    priority?: number;
    expires_at?: string;
    user_id?: number;
  }) => 
    api.post<Notification>('/notifications/', data),
  
  updateNotification: (id: number, data: {
    title?: string;
    content?: string;
    type?: string;
    priority?: number;
    expires_at?: string;
    is_read?: boolean;
  }) => 
    api.put<Notification>(`/notifications/${id}`, data),
  
  markAsRead: (id: number) => 
    api.put<Notification>(`/notifications/${id}/read`),
  
  markAllAsRead: () => 
    api.put('/notifications/read-all'),
  
  deleteNotification: (id: number) => 
    api.delete(`/notifications/${id}`),
  
  getConferenceDDLs: (params?: {
    skip?: number;
    limit?: number;
    level?: string;
    is_expired?: boolean;
    sort_by?: string;
    sort_order?: string;
    keyword?: string;
  }) => 
    api.get<ConferenceDDL[]>('/notifications/conference-ddl/', { params }),
  
  getUpcomingConferenceDDLs: (days?: number) => 
    api.get<ConferenceDDL[]>('/notifications/conference-ddl/upcoming', { params: { days } }),
  
  getConferenceDDL: (id: number) => 
    api.get<ConferenceDDL>(`/notifications/conference-ddl/${id}`),
  
  createConferenceDDL: (data: ConferenceDDLCreate) => 
    api.post<ConferenceDDL>('/notifications/conference-ddl/', data),
  
  updateConferenceDDL: (id: number, data: {
    conference_name?: string;
    conference_name_en?: string;
    level?: string;
    deadline_date?: string;
    notification_date?: string;
    conference_date?: string;
    location?: string;
    link_url?: string;
    description?: string;
    keywords?: string;
    source_url?: string;
    source_name?: string;
    is_expired?: boolean;
  }) => 
    api.put<ConferenceDDL>(`/notifications/conference-ddl/${id}`, data),
  
  deleteConferenceDDL: (id: number) => 
    api.delete(`/notifications/conference-ddl/${id}`),
  
  triggerManualCrawl: () => 
    api.post('/api/admin/crawl-conferences')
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

export const labProfileApi = {
  getLabProfiles: (params?: { skip?: number; limit?: number; is_active?: boolean }) => 
    api.get<LabProfile[]>('/lab-profiles/', { params }),
  
  getLabProfile: (id: number) => 
    api.get<LabProfile>(`/lab-profiles/${id}`),
  
  createLabProfile: (data: any) => 
    api.post<LabProfile>('/lab-profiles/', data),
  
  updateLabProfile: (id: number, data: any) => 
    api.put<LabProfile>(`/lab-profiles/${id}`, data),
  
  deleteLabProfile: (id: number) => 
    api.delete(`/lab-profiles/${id}`)
}

export const teacherApi = {
  getTeachers: (params?: { skip?: number; limit?: number; lab_profile_id?: number; is_active?: boolean }) => 
    api.get<Teacher[]>('/teachers/', { params }),
  
  getTeacher: (id: number) => 
    api.get<Teacher>(`/teachers/${id}`),
  
  createTeacher: (data: any) => 
    api.post<Teacher>('/teachers/', data),
  
  updateTeacher: (id: number, data: any) => 
    api.put<Teacher>(`/teachers/${id}`, data),
  
  deleteTeacher: (id: number) => 
    api.delete(`/teachers/${id}`)
}

export const researchDirectionApi = {
  getResearchDirections: (params?: { skip?: number; limit?: number; lab_profile_id?: number; is_active?: boolean }) => 
    api.get<ResearchDirection[]>('/research-directions/', { params }),
  
  getResearchDirection: (id: number) => 
    api.get<ResearchDirection>(`/research-directions/${id}`),
  
  createResearchDirection: (data: any) => 
    api.post<ResearchDirection>('/research-directions/', data),
  
  updateResearchDirection: (id: number, data: any) => 
    api.put<ResearchDirection>(`/research-directions/${id}`, data),
  
  deleteResearchDirection: (id: number) => 
    api.delete(`/research-directions/${id}`)
}

export const researchAchievementApi = {
  getAchievements: (params?: { skip?: number; limit?: number; lab_profile_id?: number; type?: string; is_active?: boolean }) => 
    api.get<ResearchAchievement[]>('/research-achievements/', { params }),
  
  getAchievement: (id: number) => 
    api.get<ResearchAchievement>(`/research-achievements/${id}`),
  
  createAchievement: (data: any) => 
    api.post<ResearchAchievement>('/research-achievements/', data),
  
  updateAchievement: (id: number, data: any) => 
    api.put<ResearchAchievement>(`/research-achievements/${id}`, data),
  
  deleteAchievement: (id: number) => 
    api.delete(`/research-achievements/${id}`)
}

export const labMemberApi = {
  getLabMembers: (params?: { skip?: number; limit?: number; lab_profile_id?: number; status?: string; degree?: string }) => 
    api.get<LabMember[]>('/lab-members/', { params }),
  
  getLabMember: (id: number) => 
    api.get<LabMember>(`/lab-members/${id}`),
  
  createLabMember: (data: any) => 
    api.post<LabMember>('/lab-members/', data),
  
  updateLabMember: (id: number, data: any) => 
    api.put<LabMember>(`/lab-members/${id}`, data),
  
  deleteLabMember: (id: number) => 
    api.delete(`/lab-members/${id}`)
}

export const teamActivityApi = {
  getTeamActivities: (params?: { skip?: number; limit?: number; lab_profile_id?: number; is_active?: boolean }) => 
    api.get<TeamActivity[]>('/team-activities/', { params }),
  
  getTeamActivity: (id: number) => 
    api.get<TeamActivity>(`/team-activities/${id}`),
  
  createTeamActivity: (data: any) => 
    api.post<TeamActivity>('/team-activities/', data),
  
  updateTeamActivity: (id: number, data: any) => 
    api.put<TeamActivity>(`/team-activities/${id}`, data),
  
  deleteTeamActivity: (id: number) => 
    api.delete(`/team-activities/${id}`)
}

export const serverApi = {
  getServers: (params?: { skip?: number; limit?: number; status?: string; is_monitored?: boolean }) => 
    api.get<Server[]>('/servers/', { params }),
  
  getServer: (id: number) => 
    api.get<Server>(`/servers/${id}`),
  
  createServer: (data: any) => 
    api.post<Server>('/servers/', data),
  
  updateServer: (id: number, data: any) => 
    api.put<Server>(`/servers/${id}`, data),
  
  deleteServer: (id: number) => 
    api.delete(`/servers/${id}`),
  
  getServerResources: (id: number) => 
    api.get<ServerResource>(`/servers/${id}/resources`),
  
  updateServerResources: (id: number, data: any) => 
    api.put<ServerResource>(`/servers/${id}/resources`, data)
}

export const computeTaskApi = {
  getTasks: (params?: { skip?: number; limit?: number; status?: string; server_id?: number; user_id?: number }) => 
    api.get<ComputeTask[]>('/compute-tasks/', { params }),
  
  getMyTasks: (params?: { skip?: number; limit?: number; status?: string }) => 
    api.get<ComputeTask[]>('/compute-tasks/my', { params }),
  
  getTask: (id: number) => 
    api.get<ComputeTask>(`/compute-tasks/${id}`),
  
  createTask: (data: any) => 
    api.post<ComputeTask>('/compute-tasks/', data),
  
  submitTask: (data: any) => 
    api.post<ComputeTask>('/compute-tasks/submit', data),
  
  updateTask: (id: number, data: any) => 
    api.put<ComputeTask>(`/compute-tasks/${id}`, data),
  
  cancelTask: (id: number) => 
    api.post(`/compute-tasks/${id}/cancel`),
  
  pauseTask: (id: number) => 
    api.post(`/compute-tasks/${id}/pause`),
  
  resumeTask: (id: number) => 
    api.post(`/compute-tasks/${id}/resume`),
  
  deleteTask: (id: number) => 
    api.delete(`/compute-tasks/${id}`)
}

export const usageRecordApi = {
  getUsageRecords: (params?: { 
    skip?: number; 
    limit?: number; 
    server_id?: number; 
    user_id?: number; 
    task_id?: number;
    date_from?: string;
    date_to?: string;
  }) => 
    api.get<UsageRecord[]>('/usage-records/', { params }),
  
  getMyUsageRecords: (params?: { 
    skip?: number; 
    limit?: number; 
    server_id?: number;
    date_from?: string;
    date_to?: string;
  }) => 
    api.get<UsageRecord[]>('/usage-records/my', { params }),
  
  getUsageRecord: (id: number) => 
    api.get<UsageRecord>(`/usage-records/${id}`),
  
  getUsageStats: (params?: { 
    server_id?: number; 
    user_id?: number;
    date_from?: string;
    date_to?: string;
  }) => 
    api.get<UsageStats>('/usage-records/stats/summary', { params })
}

export const financeCategoryApi = {
  getCategories: (params?: {
    skip?: number;
    limit?: number;
    type?: string;
    is_active?: boolean;
  }) =>
    api.get<FinanceCategory[]>('/finance/categories/', { params }),

  getCategoriesTree: (params?: { type?: string }) =>
    api.get<FinanceCategory[]>('/finance/categories/tree', { params }),

  getCategory: (id: number) =>
    api.get<FinanceCategory>(`/finance/categories/${id}`),

  createCategory: (data: FinanceCategoryCreate) =>
    api.post<FinanceCategory>('/finance/categories/', data),

  updateCategory: (id: number, data: FinanceCategoryUpdate) =>
    api.put<FinanceCategory>(`/finance/categories/${id}`, data),

  deleteCategory: (id: number) =>
    api.delete(`/finance/categories/${id}`),

  initDefaultCategories: () =>
    api.post('/finance/categories/init-default')
}

export const financeRecordApi = {
  getRecords: (params?: {
    skip?: number;
    limit?: number;
    type?: string;
    category_id?: number;
    date_from?: string;
    date_to?: string;
    is_approved?: boolean;
    laboratory_id?: number;
    sort_by?: string;
    sort_order?: string;
  }) =>
    api.get<FinanceRecord[]>('/finance/records/', { params }),

  getRecord: (id: number) =>
    api.get<FinanceRecord>(`/finance/records/${id}`),

  createRecord: (data: FinanceRecordCreate) =>
    api.post<FinanceRecord>('/finance/records/', data),

  updateRecord: (id: number, data: FinanceRecordUpdate) =>
    api.put<FinanceRecord>(`/finance/records/${id}`, data),

  deleteRecord: (id: number) =>
    api.delete(`/finance/records/${id}`),

  getStatsSummary: (params?: {
    date_from?: string;
    date_to?: string;
    category_id?: number;
  }) =>
    api.get<FinanceStats>('/finance/records/stats/summary', { params }),

  getStatsByCategory: (params?: {
    date_from?: string;
    date_to?: string;
    type?: string;
  }) =>
    api.get<FinanceCategoryStats[]>('/finance/records/stats/by-category', { params }),

  getStatsMonthly: (params?: { year?: number }) =>
    api.get<FinanceMonthlyStats[]>('/finance/records/stats/monthly', { params }),

  getStatsDaily: (params?: {
    date_from?: string;
    date_to?: string;
  }) =>
    api.get<FinanceDailyStats[]>('/finance/records/stats/daily', { params })
}

export const financeLogApi = {
  getLogs: (params?: {
    skip?: number;
    limit?: number;
    action?: string;
    user_id?: number;
    user_role?: string;
    record_id?: number;
    date_from?: string;
    date_to?: string;
  }) =>
    api.get<FinanceOperationLog[]>('/finance/logs/', { params }),

  getLog: (id: number) =>
    api.get<FinanceOperationLog>(`/finance/logs/${id}`),

  getLogsByRecord: (recordId: number, params?: {
    skip?: number;
    limit?: number;
  }) =>
    api.get<FinanceOperationLog[]>(`/finance/logs/record/${recordId}`, { params }),

  getActionStats: (params?: {
    date_from?: string;
    date_to?: string;
  }) =>
    api.get('/finance/logs/stats/actions', { params }),

  getUserStats: (params?: {
    date_from?: string;
    date_to?: string;
    limit?: number;
  }) =>
    api.get('/finance/logs/stats/users', { params })
}

export const paperApi = {
  getPapers: (params?: {
    skip?: number;
    limit?: number;
    paper_type?: string;
    status?: string;
    student_id?: number;
    advisor_id?: number;
    lab_profile_id?: number;
    date_from?: string;
    date_to?: string;
    keyword?: string;
    sort_by?: string;
    sort_order?: string;
  }) =>
    api.get<Paper[]>('/papers/', { params }),

  getPaper: (id: number) =>
    api.get<Paper>(`/papers/${id}`),

  createPaper: (data: PaperCreate) =>
    api.post<Paper>('/papers/', data),

  updatePaper: (id: number, data: PaperUpdate) =>
    api.put<Paper>(`/papers/${id}`, data),

  deletePaper: (id: number) =>
    api.delete(`/papers/${id}`),

  uploadFile: (paperId: number, file: File, description?: string) => {
    const formData = new FormData();
    formData.append('file', file);
    if (description) {
      formData.append('description', description);
    }
    return api.post<PaperFile>(`/papers/${paperId}/upload`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    });
  },

  downloadFile: (fileId: number) =>
    api.get(`/papers/files/${fileId}/download`, {
      responseType: 'blob'
    }),

  deleteFile: (fileId: number) =>
    api.delete(`/papers/files/${fileId}`),

  getStats: (params?: {
    paper_type?: string;
    lab_profile_id?: number;
  }) =>
    api.get<PaperStats>('/papers/stats/summary', { params })
}

export default api