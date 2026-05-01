<template>
  <el-container class="main-container">
    <el-aside :width="isCollapse ? '64px' : '220px'" class="sidebar">
      <div class="logo">
        <el-icon v-if="isCollapse" :size="24"><Monitor /></el-icon>
        <span v-else class="logo-text">实验室管理系统</span>
      </div>
      <el-menu
        :default-active="activeMenu"
        :collapse="isCollapse"
        :collapse-transition="false"
        router
        class="sidebar-menu"
      >
        <el-menu-item index="/">
          <el-icon><House /></el-icon>
          <template #title>仪表板</template>
        </el-menu-item>
        
        <el-menu-item index="/lab-intro">
          <el-icon><InfoFilled /></el-icon>
          <template #title>实验室介绍</template>
        </el-menu-item>
        
        <el-sub-menu v-if="userStore.isTeacher || userStore.isAdmin" index="lab-manage">
          <template #title>
            <el-icon><Management /></el-icon>
            <span>实验室介绍管理</span>
          </template>
          <el-menu-item index="/lab-profiles">
            <el-icon><OfficeBuilding /></el-icon>
            <template #title>实验室概况</template>
          </el-menu-item>
          <el-menu-item index="/teachers-manage">
            <el-icon><User /></el-icon>
            <template #title>教师信息</template>
          </el-menu-item>
          <el-menu-item index="/research-directions-manage">
            <el-icon><DataLine /></el-icon>
            <template #title>研究方向</template>
          </el-menu-item>
          <el-menu-item index="/research-achievements-manage">
            <el-icon><Document /></el-icon>
            <template #title>研究成果</template>
          </el-menu-item>
          <el-menu-item index="/lab-members-manage">
            <el-icon><User /></el-icon>
            <template #title>实验室成员</template>
          </el-menu-item>
          <el-menu-item index="/team-activities-manage">
            <el-icon><Calendar /></el-icon>
            <template #title>团建活动</template>
          </el-menu-item>
        </el-sub-menu>
        
        <el-sub-menu index="management">
          <template #title>
            <el-icon><Management /></el-icon>
            <span>基础管理</span>
          </template>
          <el-menu-item index="/laboratories">
            <el-icon><OfficeBuilding /></el-icon>
            <template #title>实验室管理</template>
          </el-menu-item>
          <el-menu-item index="/devices">
            <el-icon><Cpu /></el-icon>
            <template #title>设备管理</template>
          </el-menu-item>
          <el-menu-item v-if="userStore.isAdmin" index="/users">
            <el-icon><User /></el-icon>
            <template #title>用户管理</template>
          </el-menu-item>
        </el-sub-menu>
        
        <el-sub-menu index="compute">
          <template #title>
            <el-icon><DataLine /></el-icon>
            <span>算力调度</span>
          </template>
          <el-menu-item index="/servers">
            <el-icon><Cpu /></el-icon>
            <template #title>服务器管理</template>
          </el-menu-item>
          <el-menu-item index="/tasks">
            <el-icon><Document /></el-icon>
            <template #title>计算任务</template>
          </el-menu-item>
          <el-menu-item index="/usage-records">
            <el-icon><Histogram /></el-icon>
            <template #title>使用记录</template>
          </el-menu-item>
        </el-sub-menu>
        
        <el-menu-item index="/reservations">
          <el-icon><Calendar /></el-icon>
          <template #title>预约管理</template>
        </el-menu-item>
        
        <el-menu-item index="/experiments">
          <el-icon><Reading /></el-icon>
          <template #title>实验记录</template>
        </el-menu-item>
        
        <el-sub-menu index="attendance">
          <template #title>
            <el-icon><Clock /></el-icon>
            <span>考勤打卡</span>
          </template>
          <el-menu-item index="/attendance">
            <el-icon><Checked /></el-icon>
            <template #title>签到签退</template>
          </el-menu-item>
          <el-menu-item index="/workstation-status">
            <el-icon><OfficeBuilding /></el-icon>
            <template #title>工位状态</template>
          </el-menu-item>
          <el-menu-item v-if="userStore.isTeacher" index="/attendance-stats">
            <el-icon><DataLine /></el-icon>
            <template #title>考勤统计</template>
          </el-menu-item>
        </el-sub-menu>
        
        <el-menu-item v-if="userStore.isTeacher" index="/maintenance">
          <el-icon><Tools /></el-icon>
          <template #title>维护管理</template>
        </el-menu-item>
        
        <el-menu-item index="/papers">
          <el-icon><Notebook /></el-icon>
          <template #title>学生论文管理</template>
        </el-menu-item>
        
        <el-sub-menu index="finance">
          <template #title>
            <el-icon><Money /></el-icon>
            <span>财务管理</span>
          </template>
          <el-menu-item index="/finance-records">
            <el-icon><Document /></el-icon>
            <template #title>经费记录</template>
          </el-menu-item>
          <el-menu-item v-if="userStore.isTeacher || userStore.isAdmin" index="/finance-categories">
            <el-icon><FolderOpened /></el-icon>
            <template #title>经费类别</template>
          </el-menu-item>
          <el-menu-item v-if="userStore.isTeacher || userStore.isAdmin" index="/finance-stats">
            <el-icon><DataLine /></el-icon>
            <template #title>经费统计</template>
          </el-menu-item>
          <el-menu-item v-if="userStore.isTeacher || userStore.isAdmin" index="/finance-logs">
            <el-icon><Document /></el-icon>
            <template #title>操作日志</template>
          </el-menu-item>
        </el-sub-menu>
        
        <el-menu-item index="/notifications">
          <el-badge :value="notificationStore.unreadCount" :hidden="notificationStore.unreadCount === 0" is-dot>
            <el-icon><Bell /></el-icon>
          </el-badge>
          <template #title>
            <span>通知公告</span>
            <el-tag 
              v-if="notificationStore.unreadCount > 0" 
              type="danger" 
              size="small" 
              effect="dark"
              style="margin-left: 8px"
            >
              {{ notificationStore.unreadCount }}
            </el-tag>
          </template>
        </el-menu-item>
      </el-menu>
    </el-aside>
    
    <el-container>
      <el-header class="header">
        <div class="header-left">
          <el-icon class="collapse-btn" @click="toggleSidebar">
            <component :is="isCollapse ? 'Expand' : 'Fold'" />
          </el-icon>
          <el-breadcrumb separator="/">
            <el-breadcrumb-item :to="{ path: '/' }">首页</el-breadcrumb-item>
            <el-breadcrumb-item v-if="currentRoute.name !== 'Dashboard'">
              {{ currentRoute.meta.title }}
            </el-breadcrumb-item>
          </el-breadcrumb>
        </div>
        
        <div class="header-right">
          <el-tooltip content="签到" placement="bottom">
            <el-button type="primary" text @click="handleCheckIn" :disabled="todayAttendance?.check_in_time">
              <el-icon><Checked /></el-icon>
            </el-button>
          </el-tooltip>
          
          <el-tooltip content="签退" placement="bottom">
            <el-button type="success" text @click="handleCheckOut" :disabled="!todayAttendance?.check_in_time || todayAttendance?.check_out_time">
              <el-icon><Close /></el-icon>
            </el-button>
          </el-tooltip>
          
          <el-dropdown @command="handleCommand">
            <div class="user-info">
              <el-avatar :size="32" class="user-avatar">
                {{ userStore.userInfo?.name?.charAt(0) }}
              </el-avatar>
              <span class="user-name">{{ userStore.userInfo?.name }}</span>
              <el-icon><ArrowDown /></el-icon>
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">
                  <el-icon><User /></el-icon>
                  个人中心
                </el-dropdown-item>
                <el-dropdown-item divided command="logout">
                  <el-icon><SwitchButton /></el-icon>
                  退出登录
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>
      
      <el-main class="main-content">
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Monitor, House, Management, OfficeBuilding, Cpu, User,
  Calendar, Reading, Clock, Tools, Bell, Checked, Close,
  ArrowDown, Expand, Fold, SwitchButton,
  InfoFilled, DataLine, Document, Histogram,
  Money, FolderOpened, Notebook
} from '@element-plus/icons-vue'
import { useUserStore, useNotificationStore } from '../stores'
import { attendanceApi } from '../api'
import type { Attendance } from '../types'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()
const notificationStore = useNotificationStore()

const isCollapse = ref(false)
const todayAttendance = ref<Attendance | null>(null)

const activeMenu = computed(() => route.path)
const currentRoute = computed(() => route)

const toggleSidebar = () => {
  isCollapse.value = !isCollapse.value
}

const handleCommand = (command: string) => {
  if (command === 'profile') {
    router.push('/profile')
  } else if (command === 'logout') {
    ElMessageBox.confirm('确定要退出登录吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    }).then(() => {
      userStore.logout()
      router.push('/login')
      ElMessage.success('已退出登录')
    }).catch(() => {})
  }
}

const fetchTodayAttendance = async () => {
  try {
    const response = await attendanceApi.getTodayAttendance()
    todayAttendance.value = response.data
  } catch {
    todayAttendance.value = null
  }
}

const handleCheckIn = async () => {
  try {
    await attendanceApi.checkIn()
    ElMessage.success('签到成功')
    fetchTodayAttendance()
  } catch (error: any) {
    console.error('签到错误:', error)
    const detail = error.response?.data?.detail
    
    if (detail === '请选择工位') {
      try {
        await ElMessageBox.confirm(
          '您尚未绑定固定工位。\n\n建议：点击"前往绑定"设置一个固定工位，以后签到将自动使用该工位。\n\n或者：您也可以稍后在考勤管理页面临时选择工位。',
          '需要选择工位',
          {
            confirmButtonText: '前往绑定',
            cancelButtonText: '稍后再说',
            type: 'info',
          }
        )
        console.log('用户确认前往绑定')
        router.push('/attendance')
      } catch (e) {
        console.log('用户取消或关闭对话框')
      }
    } else {
      ElMessage.error(detail || '签到失败')
    }
  }
}

const handleCheckOut = async () => {
  try {
    await attendanceApi.checkOut()
    ElMessage.success('签退成功')
    fetchTodayAttendance()
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '签退失败')
  }
}

onMounted(() => {
  fetchTodayAttendance()
  notificationStore.fetchUnreadCount()
})
</script>

<style scoped>
.main-container {
  height: 100vh;
}

.sidebar {
  background: linear-gradient(180deg, #304156 0%, #1f2937 100%);
  transition: width 0.3s;
}

.logo {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-size: 18px;
  font-weight: bold;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.logo-text {
  margin-left: 10px;
}

.sidebar-menu {
  border-right: none;
  background: transparent;
}

.sidebar-menu :deep(.el-menu-item),
.sidebar-menu :deep(.el-sub-menu__title) {
  color: #bfcbd9;
}

.sidebar-menu :deep(.el-menu-item:hover),
.sidebar-menu :deep(.el-sub-menu__title:hover) {
  background-color: rgba(255, 255, 255, 0.1);
}

.sidebar-menu :deep(.el-menu-item.is-active) {
  background-color: #409eff;
  color: #fff;
}

.notification-badge {
  margin-right: 8px;
}

.header {
  background: #fff;
  box-shadow: 0 1px 4px rgba(0, 21, 41, 0.08);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 16px;
}

.collapse-btn {
  font-size: 20px;
  cursor: pointer;
  color: #606266;
  transition: color 0.3s;
}

.collapse-btn:hover {
  color: #409eff;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 16px;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  padding: 4px 8px;
  border-radius: 4px;
  transition: background-color 0.3s;
}

.user-info:hover {
  background-color: #f5f7fa;
}

.user-avatar {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
}

.user-name {
  color: #606266;
  font-size: 14px;
}

.main-content {
  background: #f0f2f5;
  padding: 24px;
  overflow-y: auto;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>