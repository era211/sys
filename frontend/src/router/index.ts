import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '../stores'
import type { RouteRecordRaw } from 'vue-router'

const routes: RouteRecordRaw[] = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/Login.vue'),
    meta: { title: '登录', requiresAuth: false }
  },
  {
    path: '/',
    component: () => import('../layouts/MainLayout.vue'),
    meta: { requiresAuth: true },
    children: [
      {
        path: '',
        name: 'Dashboard',
        component: () => import('../views/Dashboard.vue'),
        meta: { title: '仪表板' }
      },
      {
        path: 'lab-intro',
        name: 'LabIntro',
        component: () => import('../views/lab-intro/LabIntro.vue'),
        meta: { title: '实验室介绍' }
      },
      {
        path: 'lab-profiles',
        name: 'LabProfiles',
        component: () => import('../views/lab-management/LabProfileList.vue'),
        meta: { title: '实验室概况管理', requiresTeacher: true }
      },
      {
        path: 'teachers-manage',
        name: 'TeachersManage',
        component: () => import('../views/lab-management/TeacherList.vue'),
        meta: { title: '教师信息管理', requiresTeacher: true }
      },
      {
        path: 'research-directions-manage',
        name: 'ResearchDirectionsManage',
        component: () => import('../views/lab-management/ResearchDirectionList.vue'),
        meta: { title: '研究方向管理', requiresTeacher: true }
      },
      {
        path: 'research-achievements-manage',
        name: 'ResearchAchievementsManage',
        component: () => import('../views/lab-management/ResearchAchievementList.vue'),
        meta: { title: '研究成果管理', requiresTeacher: true }
      },
      {
        path: 'lab-members-manage',
        name: 'LabMembersManage',
        component: () => import('../views/lab-management/LabMemberList.vue'),
        meta: { title: '实验室成员管理', requiresTeacher: true }
      },
      {
        path: 'team-activities-manage',
        name: 'TeamActivitiesManage',
        component: () => import('../views/lab-management/TeamActivityList.vue'),
        meta: { title: '团建活动管理', requiresTeacher: true }
      },
      {
        path: 'users',
        name: 'Users',
        component: () => import('../views/users/UserList.vue'),
        meta: { title: '用户管理', requiresAdmin: true }
      },
      {
        path: 'laboratories',
        name: 'Laboratories',
        component: () => import('../views/labs/LabList.vue'),
        meta: { title: '实验室管理' }
      },
      {
        path: 'devices',
        name: 'Devices',
        component: () => import('../views/devices/DeviceList.vue'),
        meta: { title: '设备管理' }
      },
      {
        path: 'servers',
        name: 'Servers',
        component: () => import('../views/server-compute/ServerList.vue'),
        meta: { title: '服务器管理' }
      },
      {
        path: 'tasks',
        name: 'Tasks',
        component: () => import('../views/server-compute/TaskList.vue'),
        meta: { title: '计算任务' }
      },
      {
        path: 'usage-records',
        name: 'UsageRecords',
        component: () => import('../views/server-compute/UsageRecords.vue'),
        meta: { title: '使用记录' }
      },
      {
        path: 'reservations',
        name: 'Reservations',
        component: () => import('../views/reservations/ReservationList.vue'),
        meta: { title: '预约管理' }
      },
      {
        path: 'experiments',
        name: 'Experiments',
        component: () => import('../views/experiments/ExperimentList.vue'),
        meta: { title: '实验记录' }
      },
      {
        path: 'attendance',
        name: 'Attendance',
        component: () => import('../views/attendance/AttendanceRecord.vue'),
        meta: { title: '考勤管理' }
      },
      {
        path: 'workstation-status',
        name: 'WorkstationStatus',
        component: () => import('../views/attendance/WorkStationStatus.vue'),
        meta: { title: '工位状态' }
      },
      {
        path: 'attendance-stats',
        name: 'AttendanceStats',
        component: () => import('../views/attendance/AttendanceStats.vue'),
        meta: { title: '考勤统计', requiresTeacher: true }
      },
      {
        path: 'maintenance',
        name: 'Maintenance',
        component: () => import('../views/maintenance/MaintenanceList.vue'),
        meta: { title: '维护管理', requiresTeacher: true }
      },
      {
        path: 'finance-records',
        name: 'FinanceRecords',
        component: () => import('../views/finance/FinanceRecordList.vue'),
        meta: { title: '经费记录' }
      },
      {
        path: 'finance-categories',
        name: 'FinanceCategories',
        component: () => import('../views/finance/FinanceCategoryList.vue'),
        meta: { title: '经费类别', requiresTeacher: true }
      },
      {
        path: 'finance-stats',
        name: 'FinanceStats',
        component: () => import('../views/finance/FinanceStats.vue'),
        meta: { title: '经费统计', requiresTeacher: true }
      },
      {
        path: 'finance-logs',
        name: 'FinanceLogs',
        component: () => import('../views/finance/FinanceLogList.vue'),
        meta: { title: '操作日志', requiresTeacher: true }
      },
      {
        path: 'papers',
        name: 'Papers',
        component: () => import('../views/papers/PaperList.vue'),
        meta: { title: '学生论文管理' }
      },
      {
        path: 'notifications',
        name: 'Notifications',
        component: () => import('../views/notifications/NotificationList.vue'),
        meta: { title: '通知公告' }
      },
      {
        path: 'profile',
        name: 'Profile',
        component: () => import('../views/Profile.vue'),
        meta: { title: '个人中心' }
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach(async (to, from, next) => {
  const userStore = useUserStore()
  
  document.title = to.meta.title ? `${to.meta.title} - 研究生实验室管理系统` : '研究生实验室管理系统'
  
  if (userStore.token && !userStore.userInfo) {
    userStore.initFromStorage()
    if (!userStore.userInfo) {
      await userStore.fetchUserInfo()
    }
  }
  
  if (to.meta.requiresAuth !== false && !userStore.isLoggedIn) {
    next({ name: 'Login', query: { redirect: to.fullPath } })
    return
  }
  
  if (to.name === 'Login' && userStore.isLoggedIn) {
    next({ name: 'Dashboard' })
    return
  }
  
  if (to.meta.requiresAdmin && !userStore.isAdmin) {
    next({ name: 'Dashboard' })
    return
  }
  
  if (to.meta.requiresTeacher && !userStore.isTeacher) {
    next({ name: 'Dashboard' })
    return
  }
  
  next()
})

export default router