<template>
  <div class="workstation-container">
    <div class="page-header">
      <h2 class="page-title">工位状态</h2>
      <div class="header-actions">
        <el-button type="primary" @click="refreshData" :loading="loading">
          <el-icon><Refresh /></el-icon>
          刷新
        </el-button>
        <el-button v-if="isTeacher" type="success" @click="handleInitWorkstations">
          <el-icon><Plus /></el-icon>
          初始化工位
        </el-button>
      </div>
    </div>

    <el-row :gutter="20" style="margin-bottom: 20px;">
      <el-col :xs="6" :sm="6" :md="6" :lg="6">
        <el-card class="stat-card" shadow="hover">
          <div class="stat-content">
            <div class="stat-info">
              <p class="stat-label">总工位数</p>
              <p class="stat-value">{{ statusData.total }}</p>
            </div>
            <div class="stat-icon total-icon">
              <el-icon :size="24"><OfficeBuilding /></el-icon>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :xs="6" :sm="6" :md="6" :lg="6">
        <el-card class="stat-card" shadow="hover">
          <div class="stat-content">
            <div class="stat-info">
              <p class="stat-label">已占用</p>
              <p class="stat-value occupied">{{ statusData.occupied }}</p>
            </div>
            <div class="stat-icon occupied-icon">
              <el-icon :size="24"><User /></el-icon>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :xs="6" :sm="6" :md="6" :lg="6">
        <el-card class="stat-card" shadow="hover">
          <div class="stat-content">
            <div class="stat-info">
              <p class="stat-label">空闲</p>
              <p class="stat-value available">{{ statusData.available }}</p>
            </div>
            <div class="stat-icon available-icon">
              <el-icon :size="24"><CircleCheck /></el-icon>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :xs="6" :sm="6" :md="6" :lg="6">
        <el-card class="stat-card" shadow="hover">
          <div class="stat-content">
            <div class="stat-info">
              <p class="stat-label">维护中</p>
              <p class="stat-value maintenance">{{ statusData.maintenance }}</p>
            </div>
            <div class="stat-icon maintenance-icon">
              <el-icon :size="24"><Tools /></el-icon>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-card class="workstation-map-card">
      <template #header>
        <div class="card-header">
          <span>工位布局</span>
          <div class="legend">
            <span class="legend-item">
              <span class="legend-color available"></span>
              空闲
            </span>
            <span class="legend-item">
              <span class="legend-color occupied"></span>
              已占用
            </span>
            <span class="legend-item">
              <span class="legend-color maintenance"></span>
              维护中
            </span>
          </div>
        </div>
      </template>
      
      <div class="workstation-grid" v-loading="loading">
        <div 
          v-for="ws in workstations" 
          :key="ws.id" 
          class="workstation-item"
          :class="getWorkstationClass(ws)"
          @click="handleWorkstationClick(ws)"
        >
          <div class="workstation-code">{{ ws.code }}</div>
          <div class="workstation-name">{{ ws.name }}</div>
          <div class="workstation-user" v-if="ws.current_user">
            {{ ws.current_user.name }}
          </div>
          <el-tooltip 
            v-if="ws.status === 'occupied' && ws.current_user"
            :content="`使用中: ${ws.current_user.name}`"
            placement="top"
          >
            <div class="workstation-badge occupied"></div>
          </el-tooltip>
          <el-tooltip 
            v-else-if="ws.status === 'maintenance'"
            content="维护中"
            placement="top"
          >
            <div class="workstation-badge maintenance"></div>
          </el-tooltip>
          <el-tooltip 
            v-else
            content="空闲"
            placement="top"
          >
            <div class="workstation-badge available"></div>
          </el-tooltip>
        </div>
        
        <el-empty v-if="workstations.length === 0 && !loading" description="暂无工位数据" />
      </div>
    </el-card>

    <el-dialog v-model="workstationDialogVisible" title="工位详情" width="500px">
      <el-descriptions :column="2" border v-if="selectedWorkstation">
        <el-descriptions-item label="工位编号">{{ selectedWorkstation.code }}</el-descriptions-item>
        <el-descriptions-item label="工位名称">{{ selectedWorkstation.name }}</el-descriptions-item>
        <el-descriptions-item label="位置">{{ selectedWorkstation.location || '-' }}</el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="getStatusType(selectedWorkstation.status)">
            {{ getStatusText(selectedWorkstation.status) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="当前使用者">
          {{ selectedWorkstation.current_user?.name || '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="绑定用户">
          {{ selectedWorkstation.bound_user?.name || '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="行号">{{ selectedWorkstation.row || '-' }}</el-descriptions-item>
        <el-descriptions-item label="列号">{{ selectedWorkstation.col || '-' }}</el-descriptions-item>
        <el-descriptions-item label="描述" :span="2">
          {{ selectedWorkstation.description || '-' }}
        </el-descriptions-item>
      </el-descriptions>
      
      <div class="dialog-actions" style="margin-top: 20px;">
        <el-button 
          v-if="isTeacher && selectedWorkstation?.status === 'occupied' && selectedWorkstation?.current_user_id"
          type="warning"
          @click="handleForceCheckOut"
        >
          强制签退
        </el-button>
        <el-button @click="workstationDialogVisible = false">关闭</el-button>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { 
  Refresh, Plus, OfficeBuilding, User, CircleCheck, Tools 
} from '@element-plus/icons-vue'
import { useUserStore } from '../../stores'
import { workstationApi, attendanceApi } from '../../api'
import type { WorkStation } from '../../types'

const userStore = useUserStore()

const loading = ref(false)
const workstations = ref<WorkStation[]>([])
const statusData = ref({
  total: 0,
  occupied: 0,
  available: 0,
  maintenance: 0
})
const workstationDialogVisible = ref(false)
const selectedWorkstation = ref<WorkStation | null>(null)

const isTeacher = computed(() => userStore.isTeacher)

const getWorkstationClass = (ws: WorkStation) => {
  return {
    'workstation-available': ws.status === 'available',
    'workstation-occupied': ws.status === 'occupied',
    'workstation-maintenance': ws.status === 'maintenance',
    'workstation-inactive': !ws.is_active
  }
}

const getStatusType = (status: string) => {
  switch (status) {
    case 'available': return 'success'
    case 'occupied': return 'warning'
    case 'maintenance': return 'danger'
    default: return 'info'
  }
}

const getStatusText = (status: string) => {
  switch (status) {
    case 'available': return '空闲'
    case 'occupied': return '已占用'
    case 'maintenance': return '维护中'
    default: return status
  }
}

const fetchData = async () => {
  loading.value = true
  try {
    console.log('开始获取工位数据...')
    const [wsResponse, statusResponse] = await Promise.all([
      workstationApi.getWorkstations(),
      workstationApi.getWorkstationsStatus()
    ])
    console.log('工位列表响应:', wsResponse)
    console.log('状态统计响应:', statusResponse)
    
    workstations.value = wsResponse.data
    console.log('工位列表数据:', workstations.value)
    
    workstations.value.sort((a, b) => {
      const rowCompare = (a.row || 0) - (b.row || 0)
      if (rowCompare !== 0) return rowCompare
      return (a.col || 0) - (b.col || 0)
    })
    
    statusData.value = statusResponse.data
    console.log('状态统计数据:', statusData.value)
  } catch (error: any) {
    console.error('获取工位状态失败:', error)
    console.error('错误响应:', error.response)
    console.error('错误消息:', error.message)
    
    const errorMsg = error.response?.data?.detail || error.message || '获取工位状态失败'
    ElMessage.error(errorMsg)
  } finally {
    loading.value = false
  }
}

const refreshData = () => {
  fetchData()
}

const handleWorkstationClick = (ws: WorkStation) => {
  selectedWorkstation.value = ws
  workstationDialogVisible.value = true
}

const handleInitWorkstations = async () => {
  try {
    await ElMessageBox.confirm(
      '确定要初始化40个默认工位吗？此操作只会在没有工位时执行。',
      '确认初始化',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    const response = await workstationApi.initDefaultWorkstations()
    ElMessage.success(response.data.message || '初始化成功')
    fetchData()
  } catch (error: any) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.detail || '初始化失败')
    }
  }
}

const handleForceCheckOut = async () => {
  if (!selectedWorkstation.value?.current_user_id) return
  
  try {
    await ElMessageBox.confirm(
      `确定要强制签退用户 ${selectedWorkstation.value.current_user?.name} 吗？`,
      '确认强制签退',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    await attendanceApi.forceCheckOut(selectedWorkstation.value.current_user_id)
    ElMessage.success('强制签退成功')
    workstationDialogVisible.value = false
    fetchData()
  } catch (error: any) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.detail || '操作失败')
    }
  }
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.workstation-container {
  max-width: 1400px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.page-title {
  margin: 0;
  font-size: 22px;
  color: #303133;
}

.header-actions {
  display: flex;
  gap: 10px;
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

.stat-label {
  font-size: 14px;
  color: #909399;
  margin-bottom: 8px;
}

.stat-value {
  font-size: 28px;
  font-weight: 600;
  color: #303133;
  margin: 0;
}

.stat-value.occupied {
  color: #e6a23c;
}

.stat-value.available {
  color: #67c23a;
}

.stat-value.maintenance {
  color: #f56c6c;
}

.stat-icon {
  width: 50px;
  height: 50px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
}

.total-icon {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.occupied-icon {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
}

.available-icon {
  background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
}

.maintenance-icon {
  background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);
}

.workstation-map-card {
  border-radius: 12px;
  border: none;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.legend {
  display: flex;
  gap: 20px;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  color: #606266;
}

.legend-color {
  width: 12px;
  height: 12px;
  border-radius: 3px;
}

.legend-color.available {
  background: #67c23a;
}

.legend-color.occupied {
  background: #e6a23c;
}

.legend-color.maintenance {
  background: #f56c6c;
}

.workstation-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(120px, 1fr));
  gap: 16px;
  padding: 10px 0;
}

.workstation-item {
  position: relative;
  padding: 16px 12px;
  border-radius: 8px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s;
  border: 2px solid transparent;
}

.workstation-item:hover {
  transform: translateY(-2px);
}

.workstation-available {
  background: linear-gradient(135deg, #f0f9eb 0%, #e1f3d8 100%);
  border-color: #67c23a;
}

.workstation-available:hover {
  box-shadow: 0 4px 12px rgba(103, 194, 58, 0.3);
}

.workstation-occupied {
  background: linear-gradient(135deg, #fdf6ec 0%, #faecd8 100%);
  border-color: #e6a23c;
}

.workstation-occupied:hover {
  box-shadow: 0 4px 12px rgba(230, 162, 60, 0.3);
}

.workstation-maintenance {
  background: linear-gradient(135deg, #fef0f0 0%, #fde2e2 100%);
  border-color: #f56c6c;
}

.workstation-maintenance:hover {
  box-shadow: 0 4px 12px rgba(245, 108, 108, 0.3);
}

.workstation-inactive {
  opacity: 0.5;
  cursor: not-allowed;
}

.workstation-code {
  font-size: 14px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 4px;
}

.workstation-name {
  font-size: 12px;
  color: #606266;
  margin-bottom: 4px;
}

.workstation-user {
  font-size: 11px;
  color: #909399;
  background: rgba(0, 0, 0, 0.05);
  border-radius: 4px;
  padding: 2px 6px;
  margin-top: 4px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.workstation-badge {
  position: absolute;
  top: 8px;
  right: 8px;
  width: 10px;
  height: 10px;
  border-radius: 50%;
}

.workstation-badge.available {
  background: #67c23a;
  box-shadow: 0 0 6px #67c23a;
}

.workstation-badge.occupied {
  background: #e6a23c;
  box-shadow: 0 0 6px #e6a23c;
}

.workstation-badge.maintenance {
  background: #f56c6c;
  box-shadow: 0 0 6px #f56c6c;
}

.dialog-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}
</style>