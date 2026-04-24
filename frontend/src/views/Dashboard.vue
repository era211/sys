<template>
  <div class="dashboard-container">
    <div class="page-header">
      <div>
        <h2 class="page-title">仪表板</h2>
        <p class="page-subtitle">欢迎回来，{{ userStore.userInfo?.name }}！这是您的实验室概览</p>
      </div>
    </div>

    <el-row :gutter="20" class="stats-row">
      <el-col :xs="12" :sm="12" :md="6" :lg="6">
        <el-card class="stat-card" shadow="hover">
          <div class="stat-content">
            <div class="stat-info">
              <p class="stat-label">总用户数</p>
              <p class="stat-value">{{ stats.total_users }}</p>
            </div>
            <div class="stat-icon user-icon">
              <el-icon :size="28"><User /></el-icon>
            </div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :xs="12" :sm="12" :md="6" :lg="6">
        <el-card class="stat-card" shadow="hover">
          <div class="stat-content">
            <div class="stat-info">
              <p class="stat-label">实验室数量</p>
              <p class="stat-value">{{ stats.total_laboratories }}</p>
            </div>
            <div class="stat-icon lab-icon">
              <el-icon :size="28"><OfficeBuilding /></el-icon>
            </div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :xs="12" :sm="12" :md="6" :lg="6">
        <el-card class="stat-card" shadow="hover">
          <div class="stat-content">
            <div class="stat-info">
              <p class="stat-label">设备总数</p>
              <p class="stat-value">{{ stats.total_devices }}</p>
              <p class="stat-sub">
                <span class="text-success">在用: {{ stats.active_devices }}</span>
                <span class="text-warning">维护: {{ stats.maintenance_devices }}</span>
              </p>
            </div>
            <div class="stat-icon device-icon">
              <el-icon :size="28"><Cpu /></el-icon>
            </div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :xs="12" :sm="12" :md="6" :lg="6">
        <el-card class="stat-card" shadow="hover">
          <div class="stat-content">
            <div class="stat-info">
              <p class="stat-label">今日考勤</p>
              <p class="stat-value">{{ stats.today_attendances }}</p>
              <p class="stat-sub">
                <span class="text-warning">待审核预约: {{ stats.pending_reservations }}</span>
              </p>
            </div>
            <div class="stat-icon attendance-icon">
              <el-icon :size="28"><Clock /></el-icon>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20">
      <el-col :xs="24" :sm="24" :md="16" :lg="16">
        <el-card class="content-card">
          <template #header>
            <div class="card-header">
              <span class="card-title">最近活动</span>
              <el-button type="primary" text @click="router.push('/experiments')">
                查看更多
                <el-icon><ArrowRight /></el-icon>
              </el-button>
            </div>
          </template>
          
          <el-timeline v-if="activities.length > 0">
            <el-timeline-item
              v-for="activity in activities"
              :key="activity.id"
              :type="getActivityType(activity.type)"
              :timestamp="formatTime(activity.created_at)"
              placement="top"
            >
              <el-card shadow="never" class="activity-card">
                <p class="activity-title">{{ activity.title }}</p>
                <el-tag :type="getStatusType(activity.status)" size="small">
                  {{ getStatusText(activity.status) }}
                </el-tag>
              </el-card>
            </el-timeline-item>
          </el-timeline>
          
          <el-empty v-else description="暂无活动记录" />
        </el-card>
      </el-col>
      
      <el-col :xs="24" :sm="24" :md="8" :lg="8">
        <el-card class="content-card">
          <template #header>
            <div class="card-header">
              <span class="card-title">快速操作</span>
            </div>
          </template>
          
          <div class="quick-actions">
            <router-link to="/reservations" class="quick-action-item">
              <div class="action-icon reservation-icon">
                <el-icon :size="24"><Calendar /></el-icon>
              </div>
              <span>预约实验室</span>
            </router-link>
            
            <router-link to="/experiments" class="quick-action-item">
              <div class="action-icon experiment-icon">
                <el-icon :size="24"><Reading /></el-icon>
              </div>
              <span>新建实验</span>
            </router-link>
            
            <router-link to="/devices" class="quick-action-item">
              <div class="action-icon device-icon">
                <el-icon :size="24"><Cpu /></el-icon>
              </div>
              <span>设备管理</span>
            </router-link>
            
            <router-link to="/attendance" class="quick-action-item">
              <div class="action-icon attendance-icon">
                <el-icon :size="24"><Clock /></el-icon>
              </div>
              <span>考勤记录</span>
            </router-link>
          </div>
        </el-card>
        
        <el-card class="content-card" style="margin-top: 20px;">
          <template #header>
            <div class="card-header">
              <span class="card-title">设备状态分布</span>
            </div>
          </template>
          
          <div class="device-status">
            <div class="status-item">
              <div class="status-dot available"></div>
              <span>可用</span>
              <span class="status-count">{{ deviceDistribution.available }}</span>
            </div>
            <div class="status-item">
              <div class="status-dot in-use"></div>
              <span>使用中</span>
              <span class="status-count">{{ deviceDistribution.in_use }}</span>
            </div>
            <div class="status-item">
              <div class="status-dot maintenance"></div>
              <span>维护中</span>
              <span class="status-count">{{ deviceDistribution.maintenance }}</span>
            </div>
            <div class="status-item">
              <div class="status-dot unavailable"></div>
              <span>不可用</span>
              <span class="status-count">{{ deviceDistribution.unavailable }}</span>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import {
  User, OfficeBuilding, Cpu, Clock, ArrowRight,
  Calendar, Reading
} from '@element-plus/icons-vue'
import { useUserStore } from '../stores'
import { dashboardApi } from '../api'
import type { DashboardStats } from '../types'

const router = useRouter()
const userStore = useUserStore()

const stats = reactive<DashboardStats>({
  total_users: 0,
  total_laboratories: 0,
  total_devices: 0,
  total_experiments: 0,
  today_attendances: 0,
  pending_reservations: 0,
  active_devices: 0,
  maintenance_devices: 0
})

const activities = ref<any[]>([])

const deviceDistribution = reactive({
  available: 0,
  in_use: 0,
  maintenance: 0,
  unavailable: 0
})

const fetchData = async () => {
  try {
    const [statsResponse, activitiesResponse, distributionResponse] = await Promise.all([
      dashboardApi.getStats(),
      dashboardApi.getRecentActivities(10),
      dashboardApi.getDeviceDistribution()
    ])
    
    Object.assign(stats, statsResponse.data)
    activities.value = activitiesResponse.data
    
    distributionResponse.data.status.forEach((item: any) => {
      if (item.status === 'available') deviceDistribution.available = item.count
      if (item.status === 'in_use') deviceDistribution.in_use = item.count
      if (item.status === 'maintenance') deviceDistribution.maintenance = item.count
      if (item.status === 'unavailable') deviceDistribution.unavailable = item.count
    })
  } catch (error) {
    console.error('获取仪表板数据失败:', error)
  }
}

const getActivityType = (type: string) => {
  return type === 'experiment' ? 'primary' : 'success'
}

const getStatusType = (status: string) => {
  const map: Record<string, string> = {
    'draft': 'info',
    'in_progress': 'primary',
    'completed': 'success',
    'pending': 'warning',
    'approved': 'success',
    'rejected': 'danger'
  }
  return map[status] || 'info'
}

const getStatusText = (status: string) => {
  const map: Record<string, string> = {
    'draft': '草稿',
    'in_progress': '进行中',
    'completed': '已完成',
    'pending': '待审核',
    'approved': '已通过',
    'rejected': '已拒绝'
  }
  return map[status] || status
}

const formatTime = (time: string) => {
  const date = new Date(time)
  return date.toLocaleString('zh-CN')
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.dashboard-container {
  max-width: 1400px;
  margin: 0 auto;
}

.page-header {
  margin-bottom: 24px;
}

.page-subtitle {
  font-size: 14px;
  color: #909399;
  margin-top: 4px;
}

.stats-row {
  margin-bottom: 24px;
}

.stat-card {
  border-radius: 12px;
  border: none;
  transition: all 0.3s;
}

.stat-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
}

.stat-content {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.stat-info {
  flex: 1;
}

.stat-label {
  font-size: 14px;
  color: #909399;
  margin-bottom: 8px;
}

.stat-value {
  font-size: 32px;
  font-weight: 600;
  color: #303133;
  margin: 0;
}

.stat-sub {
  font-size: 12px;
  margin-top: 4px;
}

.stat-sub .text-success {
  color: #67c23a;
}

.stat-sub .text-warning {
  color: #e6a23c;
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
}

.user-icon {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.lab-icon {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
}

.device-icon {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
}

.attendance-icon {
  background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
}

.content-card {
  border-radius: 12px;
  border: none;
}

.card-title {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.activity-card {
  padding: 12px 16px;
  background: #f5f7fa;
}

.activity-title {
  margin: 0 0 8px 0;
  color: #303133;
  font-size: 14px;
}

.quick-actions {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 12px;
}

.quick-action-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 20px;
  border-radius: 8px;
  background: #f5f7fa;
  text-decoration: none;
  color: #606266;
  transition: all 0.3s;
  cursor: pointer;
}

.quick-action-item:hover {
  background: #ecf5ff;
  color: #409eff;
  transform: translateY(-2px);
}

.action-icon {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 8px;
  color: #fff;
}

.reservation-icon {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.experiment-icon {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
}

.device-status {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.status-item {
  display: flex;
  align-items: center;
  gap: 12px;
}

.status-dot {
  width: 12px;
  height: 12px;
  border-radius: 50%;
}

.status-dot.available {
  background: #67c23a;
}

.status-dot.in-use {
  background: #409eff;
}

.status-dot.maintenance {
  background: #e6a23c;
}

.status-dot.unavailable {
  background: #f56c6c;
}

.status-count {
  margin-left: auto;
  font-weight: 600;
  color: #303133;
}
</style>