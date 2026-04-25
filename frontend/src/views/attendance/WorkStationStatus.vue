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
          <span>实验室工位布局图（8行 × 5列 = 40个工位）</span>
          <div class="legend">
            <span class="legend-item">
              <span class="legend-icon available">
                <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                  <rect x="3" y="4" width="18" height="16" rx="2" stroke="currentColor" stroke-width="2"/>
                  <circle cx="12" cy="12" r="3" fill="currentColor"/>
                </svg>
              </span>
              空闲
            </span>
            <span class="legend-item">
              <span class="legend-icon occupied">
                <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                  <rect x="3" y="4" width="18" height="16" rx="2" stroke="currentColor" stroke-width="2"/>
                  <path d="M12 8C13.6569 8 15 9.34315 15 11C15 12.6569 13.6569 14 12 14C10.3431 14 9 12.6569 9 11C9 9.34315 10.3431 8 12 8Z" fill="currentColor"/>
                  <path d="M8 17C8 15.3431 9.79086 14 12 14C14.2091 14 16 15.3431 16 17V18H8V17Z" fill="currentColor"/>
                </svg>
              </span>
              已占用
            </span>
            <span class="legend-item">
              <span class="legend-icon maintenance">
                <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                  <rect x="3" y="4" width="18" height="16" rx="2" stroke="currentColor" stroke-width="2"/>
                  <path d="M14.679 7.85777L16.4142 6.12253C17.1953 5.34148 18.4616 5.34148 19.2426 6.12253C20.0237 6.90358 20.0237 8.16991 19.2426 8.95096L17.5074 10.6862M14.679 7.85777L10.1005 12.4362L9.34315 17.3906L14.2976 16.6333L18.8761 12.0548M14.679 7.85777L11.9749 5.15364M10.1005 12.4362L5.522 17.0147" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                </svg>
              </span>
              维护中
            </span>
          </div>
        </div>
      </template>
      
      <div class="workstation-layout" v-loading="loading">
        <div class="lab-header">
          <div class="lab-door">
            <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="M4 3H20V21H4V3Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
              <path d="M16 12C16.5523 12 17 11.5523 17 11C17 10.4477 16.5523 10 16 10C15.4477 10 15 10.4477 15 11C15 11.5523 15.4477 12 16 12Z" fill="currentColor"/>
            </svg>
            <span>入口</span>
          </div>
        </div>
        
        <div class="workstation-grid" v-if="workstations.length > 0">
          <template v-for="row in 8" :key="'row-' + row">
            <div class="row-label">第{{ row }}排</div>
            <div 
              v-for="col in 5" 
              :key="'cell-' + row + '-' + col"
              class="workstation-cell"
            >
              <div 
                v-if="getWorkstationByPosition(row, col) as WorkStation"
                class="workstation-seat"
                :class="getSeatClass(getWorkstationByPosition(row, col) as WorkStation)"
                @click="handleWorkstationClick(getWorkstationByPosition(row, col) as WorkStation)"
              >
                <div class="seat-top">
                  <div class="seat-monitor"></div>
                </div>
                <div class="seat-bottom">
                  <div class="seat-chair">
                    <div class="chair-back"></div>
                    <div class="chair-seat"></div>
                  </div>
                </div>
                <div class="seat-info">
                  <div class="seat-code">{{ (getWorkstationByPosition(row, col) as WorkStation).code }}</div>
                  <div class="seat-status-icon" :class="(getWorkstationByPosition(row, col) as WorkStation).status">
                    <el-icon v-if="(getWorkstationByPosition(row, col) as WorkStation).status === 'occupied'">
                      <User />
                    </el-icon>
                    <el-icon v-else-if="(getWorkstationByPosition(row, col) as WorkStation).status === 'maintenance'">
                      <Tools />
                    </el-icon>
                    <el-icon v-else>
                      <CircleCheck />
                    </el-icon>
                  </div>
                </div>
                <el-tooltip 
                  v-if="(getWorkstationByPosition(row, col) as WorkStation).status === 'occupied' && (getWorkstationByPosition(row, col) as WorkStation).current_user"
                  :content="`${(getWorkstationByPosition(row, col) as WorkStation).code} - 使用中: ${(getWorkstationByPosition(row, col) as WorkStation).current_user?.name}`"
                  placement="top"
                  :show-after="300"
                >
                  <div class="seat-overlay"></div>
                </el-tooltip>
                <el-tooltip 
                  v-else-if="(getWorkstationByPosition(row, col) as WorkStation).status === 'maintenance'"
                  :content="`${(getWorkstationByPosition(row, col) as WorkStation).code} - 维护中`"
                  placement="top"
                  :show-after="300"
                >
                  <div class="seat-overlay"></div>
                </el-tooltip>
                <el-tooltip 
                  v-else
                  :content="`${(getWorkstationByPosition(row, col) as WorkStation).code} - 空闲`"
                  placement="top"
                  :show-after="300"
                >
                  <div class="seat-overlay"></div>
                </el-tooltip>
              </div>
              <div v-else class="workstation-cell empty">
                <span class="empty-text">--</span>
              </div>
            </div>
          </template>
        </div>
        
        <div class="col-labels" v-if="workstations.length > 0">
          <div class="col-label-spacer"></div>
          <div v-for="col in 5" :key="'col-label-' + col" class="col-label">
            第{{ col }}列
          </div>
        </div>
        
        <el-empty v-if="workstations.length === 0 && !loading" description="暂无工位数据，请点击'初始化工位'按钮创建40个默认工位" />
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

const getWorkstationByPosition = (row: number, col: number): WorkStation | undefined => {
  return workstations.value.find(ws => ws.row === row && ws.col === col)
}

const getSeatClass = (ws: WorkStation) => {
  return {
    'seat-available': ws.status === 'available',
    'seat-occupied': ws.status === 'occupied',
    'seat-maintenance': ws.status === 'maintenance',
    'seat-inactive': !ws.is_active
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
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.legend {
  display: flex;
  gap: 24px;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  color: #606266;
  font-weight: normal;
}

.legend-icon {
  width: 28px;
  height: 28px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 6px;
  padding: 4px;
}

.legend-icon svg {
  width: 20px;
  height: 20px;
}

.legend-icon.available {
  background: #f0f9eb;
  color: #67c23a;
}

.legend-icon.occupied {
  background: #fdf6ec;
  color: #e6a23c;
}

.legend-icon.maintenance {
  background: #fef0f0;
  color: #f56c6c;
}

.workstation-layout {
  padding: 20px;
  background: linear-gradient(180deg, #f8f9fa 0%, #f0f2f5 100%);
  border-radius: 12px;
  min-height: 400px;
}

.lab-header {
  display: flex;
  justify-content: flex-end;
  margin-bottom: 20px;
  padding-right: 40px;
}

.lab-door {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
  color: #909399;
  font-size: 12px;
}

.lab-door svg {
  width: 40px;
  height: 40px;
  color: #409eff;
}

.workstation-grid {
  display: grid;
  grid-template-columns: auto repeat(5, 1fr);
  gap: 12px;
  align-items: center;
}

.row-label {
  text-align: right;
  padding-right: 12px;
  font-size: 13px;
  font-weight: 600;
  color: #909399;
  min-width: 60px;
}

.workstation-cell {
  aspect-ratio: 1;
  min-width: 80px;
  min-height: 80px;
}

.workstation-cell.empty {
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(0, 0, 0, 0.03);
  border-radius: 8px;
  border: 1px dashed #dcdfe6;
}

.empty-text {
  font-size: 12px;
  color: #c0c4cc;
}

.workstation-seat {
  position: relative;
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.3s ease;
  border-radius: 10px;
  padding: 8px;
  box-sizing: border-box;
}

.seat-top {
  display: flex;
  justify-content: center;
  margin-bottom: 4px;
}

.seat-monitor {
  width: 40px;
  height: 24px;
  background: linear-gradient(180deg, #606266 0%, #4a4c50 100%);
  border-radius: 4px 4px 2px 2px;
  position: relative;
  border-bottom: 4px solid #303133;
}

.seat-monitor::after {
  content: '';
  position: absolute;
  bottom: -8px;
  left: 50%;
  transform: translateX(-50%);
  width: 20px;
  height: 4px;
  background: #606266;
  border-radius: 2px;
}

.seat-bottom {
  display: flex;
  justify-content: center;
  margin-top: 8px;
}

.seat-chair {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.chair-back {
  width: 30px;
  height: 16px;
  border-radius: 4px 4px 0 0;
  margin-bottom: 2px;
}

.chair-seat {
  width: 36px;
  height: 8px;
  border-radius: 2px;
}

.seat-info {
  position: absolute;
  bottom: 6px;
  left: 0;
  right: 0;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 8px;
}

.seat-code {
  font-size: 10px;
  font-weight: 600;
  color: rgba(0, 0, 0, 0.6);
}

.seat-status-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 18px;
  height: 18px;
  border-radius: 50%;
  font-size: 12px;
}

.seat-status-icon.available {
  background: rgba(103, 194, 58, 0.2);
  color: #67c23a;
}

.seat-status-icon.occupied {
  background: rgba(230, 162, 60, 0.2);
  color: #e6a23c;
}

.seat-status-icon.maintenance {
  background: rgba(245, 108, 108, 0.2);
  color: #f56c6c;
}

.seat-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  border-radius: 10px;
}

.seat-available {
  background: linear-gradient(135deg, #f0f9eb 0%, #e1f3d8 100%);
  border: 2px solid rgba(103, 194, 58, 0.4);
  box-shadow: 0 2px 8px rgba(103, 194, 58, 0.15);
}

.seat-available .chair-back,
.seat-available .chair-seat {
  background: linear-gradient(180deg, #67c23a 0%, #529b2e 100%);
}

.seat-available:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 20px rgba(103, 194, 58, 0.3);
  border-color: #67c23a;
}

.seat-occupied {
  background: linear-gradient(135deg, #fdf6ec 0%, #faecd8 100%);
  border: 2px solid rgba(230, 162, 60, 0.4);
  box-shadow: 0 2px 8px rgba(230, 162, 60, 0.15);
}

.seat-occupied .chair-back,
.seat-occupied .chair-seat {
  background: linear-gradient(180deg, #e6a23c 0%, #c2842a 100%);
}

.seat-occupied:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 20px rgba(230, 162, 60, 0.3);
  border-color: #e6a23c;
}

.seat-maintenance {
  background: linear-gradient(135deg, #fef0f0 0%, #fde2e2 100%);
  border: 2px solid rgba(245, 108, 108, 0.4);
  box-shadow: 0 2px 8px rgba(245, 108, 108, 0.15);
}

.seat-maintenance .chair-back,
.seat-maintenance .chair-seat {
  background: linear-gradient(180deg, #f56c6c 0%, #d44d4d 100%);
}

.seat-maintenance:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 20px rgba(245, 108, 108, 0.3);
  border-color: #f56c6c;
}

.seat-inactive {
  opacity: 0.5;
  cursor: not-allowed;
}

.col-labels {
  display: grid;
  grid-template-columns: auto repeat(5, 1fr);
  gap: 12px;
  margin-top: 12px;
}

.col-label-spacer {
  min-width: 60px;
}

.col-label {
  text-align: center;
  font-size: 13px;
  font-weight: 600;
  color: #909399;
}

.dialog-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}
</style>