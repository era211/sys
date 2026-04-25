<template>
  <div class="workstation-container">
    <div class="page-header">
      <h2 class="page-title">
        <span class="title-icon">
          <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M19 21V5C19 4.46957 18.7893 3.96086 18.4142 3.58579C18.0391 3.21071 17.5304 3 17 3H7C6.46957 3 5.96086 3.21071 5.58579 3.58579C5.21071 3.96086 5 4.46957 5 5V21" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M2 21H22" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M16 9H8" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M16 13H8" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M10 17H14" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </span>
        实验室工位状态
      </h2>
      <div class="header-actions">
        <el-button type="primary" @click="refreshData" :loading="loading" class="refresh-btn">
          <el-icon class="btn-icon"><Refresh /></el-icon>
          刷新数据
        </el-button>
        <el-button v-if="isTeacher" type="success" @click="handleInitWorkstations" class="init-btn">
          <el-icon class="btn-icon"><Plus /></el-icon>
          初始化工位
        </el-button>
      </div>
    </div>

    <div class="stats-section">
      <div class="stat-card total">
        <div class="stat-icon-wrapper">
          <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M19 21V5C19 4.46957 18.7893 3.96086 18.4142 3.58579C18.0391 3.21071 17.5304 3 17 3H7C6.46957 3 5.96086 3.21071 5.58579 3.58579C5.21071 3.96086 5 4.46957 5 5V21" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M2 21H22" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </div>
        <div class="stat-info">
          <p class="stat-label">总工位数</p>
          <p class="stat-value">{{ statusData.total }}</p>
        </div>
      </div>
      
      <div class="stat-card available">
        <div class="stat-icon-wrapper">
          <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M22 11.08V12C21.9988 14.1564 21.3005 16.2547 20.0093 17.9818C18.7182 19.709 16.9033 20.9725 14.8354 21.5839C12.7674 22.1953 10.5573 22.1219 8.53447 21.3746C6.51168 20.6273 4.78465 19.2461 3.61096 17.4371C2.43727 15.628 1.87979 13.4881 2.02168 11.3363C2.16356 9.18455 2.99721 7.13631 4.39828 5.49706C5.79935 3.85781 7.69279 2.71537 9.79619 2.24013C11.8996 1.7649 14.1003 1.98232 16.07 2.85999" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M9 12L11 14L15 10" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </div>
        <div class="stat-info">
          <p class="stat-label">空闲工位</p>
          <p class="stat-value">{{ statusData.available }}</p>
        </div>
        <div class="stat-bar">
          <div class="bar-fill" :style="{ width: getPercentage(statusData.available, statusData.total) + '%' }"></div>
        </div>
      </div>
      
      <div class="stat-card occupied">
        <div class="stat-icon-wrapper">
          <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M20 21V19C20 17.9391 19.5786 16.9217 18.8284 16.1716C18.0783 15.4214 17.0609 15 16 15H8C6.93913 15 5.92172 15.4214 5.17157 16.1716C4.42143 16.9217 4 17.9391 4 19V21" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M12 11C14.2091 11 16 9.20914 16 7C16 4.79086 14.2091 3 12 3C9.79086 3 8 4.79086 8 7C8 9.20914 9.79086 11 12 11Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </div>
        <div class="stat-info">
          <p class="stat-label">已占用</p>
          <p class="stat-value">{{ statusData.occupied }}</p>
        </div>
        <div class="stat-bar">
          <div class="bar-fill" :style="{ width: getPercentage(statusData.occupied, statusData.total) + '%' }"></div>
        </div>
      </div>
      
      <div class="stat-card maintenance">
        <div class="stat-icon-wrapper">
          <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M14.679 7.85777L16.4142 6.12253C17.1953 5.34148 18.4616 5.34148 19.2426 6.12253C20.0237 6.90358 20.0237 8.16991 19.2426 8.95096L17.5074 10.6862M14.679 7.85777L10.1005 12.4362L9.34315 17.3906L14.2976 16.6333L18.8761 12.0548M14.679 7.85777L11.9749 5.15364M10.1005 12.4362L5.522 17.0147" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </div>
        <div class="stat-info">
          <p class="stat-label">维护中</p>
          <p class="stat-value">{{ statusData.maintenance }}</p>
        </div>
        <div class="stat-bar">
          <div class="bar-fill" :style="{ width: getPercentage(statusData.maintenance, statusData.total) + '%' }"></div>
        </div>
      </div>
    </div>

    <div class="lab-section">
      <div class="section-header">
        <h3 class="section-title">实验室工位布局图</h3>
        <div class="legend-section">
          <div class="legend-item available">
            <div class="legend-dot">
              <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                <path d="M22 11.08V12C21.9988 14.1564 21.3005 16.2547 20.0093 17.9818C18.7182 19.709 16.9033 20.9725 14.8354 21.5839C12.7674 22.1953 10.5573 22.1219 8.53447 21.3746C6.51168 20.6273 4.78465 19.2461 3.61096 17.4371C2.43727 15.628 1.87979 13.4881 2.02168 11.3363C2.16356 9.18455 2.99721 7.13631 4.39828 5.49706C5.79935 3.85781 7.69279 2.71537 9.79619 2.24013C11.8996 1.7649 14.1003 1.98232 16.07 2.85999" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                <path d="M9 12L11 14L15 10" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
              </svg>
            </div>
            <span class="legend-text">空闲</span>
          </div>
          <div class="legend-item occupied">
            <div class="legend-dot">
              <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                <path d="M20 21V19C20 17.9391 19.5786 16.9217 18.8284 16.1716C18.0783 15.4214 17.0609 15 16 15H8C6.93913 15 5.92172 15.4214 5.17157 16.1716C4.42143 16.9217 4 17.9391 4 19V21" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                <path d="M12 11C14.2091 11 16 9.20914 16 7C16 4.79086 14.2091 3 12 3C9.79086 3 8 4.79086 8 7C8 9.20914 9.79086 11 12 11Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
              </svg>
            </div>
            <span class="legend-text">已占用</span>
          </div>
          <div class="legend-item maintenance">
            <div class="legend-dot">
              <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                <path d="M14.679 7.85777L16.4142 6.12253C17.1953 5.34148 18.4616 5.34148 19.2426 6.12253C20.0237 6.90358 20.0237 8.16991 19.2426 8.95096L17.5074 10.6862M14.679 7.85777L10.1005 12.4362L9.34315 17.3906L14.2976 16.6333L18.8761 12.0548M14.679 7.85777L11.9749 5.15364M10.1005 12.4362L5.522 17.0147" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
              </svg>
            </div>
            <span class="legend-text">维护中</span>
          </div>
        </div>
      </div>

      <div class="lab-container" v-loading="loading">
        <div class="lab-floor">
          <div class="lab-entrance">
            <div class="entrance-sign">
              <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                <path d="M4 3H20V21H4V3Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                <path d="M16 12C16.5523 12 17 11.5523 17 11C17 10.4477 16.5523 10 16 10C15.4477 10 15 10.4477 15 11C15 11.5523 15.4477 12 16 12Z" fill="currentColor"/>
              </svg>
              <span>入口</span>
            </div>
          </div>

          <div class="column-labels">
            <div class="column-label" v-for="col in 5" :key="'col-label-' + col">
              <span class="label-text">第{{ col }}列</span>
            </div>
          </div>

          <div class="workstation-area">
            <div class="workstation-grid" v-if="workstationGrid.length > 0">
              <template v-for="(row, rowIndex) in workstationGrid" :key="'row-' + rowIndex">
                <div class="row-label">
                  <span class="label-text">第{{ rowIndex + 1 }}排</span>
                </div>
                <div 
                  v-for="(ws, colIndex) in row" 
                  :key="'cell-' + rowIndex + '-' + colIndex"
                  class="workstation-slot"
                >
                  <div 
                    v-if="ws"
                    class="workstation-card"
                    :class="getCardClass(ws)"
                    @click="handleWorkstationClick(ws)"
                  >
                    <div class="workstation-top">
                      <div class="workstation-monitor">
                        <div class="monitor-screen"></div>
                        <div class="monitor-stand"></div>
                      </div>
                    </div>
                    
                    <div class="workstation-desk"></div>
                    
                    <div class="workstation-bottom">
                      <div class="workstation-chair" :class="ws.status">
                        <div class="chair-back"></div>
                        <div class="chair-seat"></div>
                        <div class="chair-legs"></div>
                      </div>
                    </div>

                    <div class="workstation-info">
                      <div class="workstation-code">{{ ws.code }}</div>
                      <div class="workstation-status-badge" :class="ws.status">
                        <span class="status-dot"></span>
                        <span class="status-text">{{ getStatusText(ws.status) }}</span>
                      </div>
                    </div>

                    <div class="workstation-overlay" :class="ws.status">
                      <div class="overlay-content">
                        <div class="overlay-icon" v-if="ws.status === 'available'">
                          <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                            <path d="M22 11.08V12C21.9988 14.1564 21.3005 16.2547 20.0093 17.9818C18.7182 19.709 16.9033 20.9725 14.8354 21.5839C12.7674 22.1953 10.5573 22.1219 8.53447 21.3746C6.51168 20.6273 4.78465 19.2461 3.61096 17.4371C2.43727 15.628 1.87979 13.4881 2.02168 11.3363C2.16356 9.18455 2.99721 7.13631 4.39828 5.49706C5.79935 3.85781 7.69279 2.71537 9.79619 2.24013C11.8996 1.7649 14.1003 1.98232 16.07 2.85999" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                            <path d="M9 12L11 14L15 10" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                          </svg>
                        </div>
                        <div class="overlay-icon" v-else-if="ws.status === 'occupied' && ws.current_user">
                          <div class="user-avatar">
                            <span class="avatar-text">{{ ws.current_user?.name?.charAt(0) || '?' }}</span>
                          </div>
                        </div>
                        <div class="overlay-icon" v-else-if="ws.status === 'maintenance'">
                          <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                            <path d="M14.679 7.85777L16.4142 6.12253C17.1953 5.34148 18.4616 5.34148 19.2426 6.12253C20.0237 6.90358 20.0237 8.16991 19.2426 8.95096L17.5074 10.6862M14.679 7.85777L10.1005 12.4362L9.34315 17.3906L14.2976 16.6333L18.8761 12.0548M14.679 7.85777L11.9749 5.15364M10.1005 12.4362L5.522 17.0147" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                          </svg>
                        </div>
                        <div class="overlay-text" v-if="ws.status === 'occupied' && ws.current_user">
                          {{ ws.current_user?.name }}
                        </div>
                        <div class="overlay-text" v-else>
                          {{ getStatusText(ws.status) }}
                        </div>
                      </div>
                    </div>
                  </div>
                  <div v-else class="workstation-empty">
                    <span class="empty-label">--</span>
                  </div>
                </div>
              </template>
            </div>
          </div>

          <div class="lab-corridor">
            <div class="corridor-line"></div>
          </div>

          <div class="lab-wall bottom">
            <div class="wall-pattern"></div>
          </div>
        </div>

        <el-empty v-if="workstations.length === 0 && !loading" description="暂无工位数据，请点击'初始化工位'按钮创建40个默认工位" />
      </div>
    </div>

    <el-dialog v-model="workstationDialogVisible" title="工位详情" width="550px" class="workstation-dialog">
      <template #header>
        <div class="dialog-header">
          <div class="header-icon" :class="selectedWorkstation?.status">
            <svg v-if="selectedWorkstation?.status === 'available'" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="M22 11.08V12C21.9988 14.1564 21.3005 16.2547 20.0093 17.9818C18.7182 19.709 16.9033 20.9725 14.8354 21.5839C12.7674 22.1953 10.5573 22.1219 8.53447 21.3746C6.51168 20.6273 4.78465 19.2461 3.61096 17.4371C2.43727 15.628 1.87979 13.4881 2.02168 11.3363C2.16356 9.18455 2.99721 7.13631 4.39828 5.49706C5.79935 3.85781 7.69279 2.71537 9.79619 2.24013C11.8996 1.7649 14.1003 1.98232 16.07 2.85999" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
              <path d="M9 12L11 14L15 10" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
            <svg v-else-if="selectedWorkstation?.status === 'occupied'" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="M20 21V19C20 17.9391 19.5786 16.9217 18.8284 16.1716C18.0783 15.4214 17.0609 15 16 15H8C6.93913 15 5.92172 15.4214 5.17157 16.1716C4.42143 16.9217 4 17.9391 4 19V21" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
              <path d="M12 11C14.2091 11 16 9.20914 16 7C16 4.79086 14.2091 3 12 3C9.79086 3 8 4.79086 8 7C8 9.20914 9.79086 11 12 11Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
            <svg v-else viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="M14.679 7.85777L16.4142 6.12253C17.1953 5.34148 18.4616 5.34148 19.2426 6.12253C20.0237 6.90358 20.0237 8.16991 19.2426 8.95096L17.5074 10.6862M14.679 7.85777L10.1005 12.4362L9.34315 17.3906L14.2976 16.6333L18.8761 12.0548M14.679 7.85777L11.9749 5.15364M10.1005 12.4362L5.522 17.0147" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </div>
          <div class="header-info">
            <span class="header-title">{{ selectedWorkstation?.name }}</span>
            <el-tag :type="getStatusType(selectedWorkstation?.status || '')" size="large">
              {{ getStatusText(selectedWorkstation?.status || '') }}
            </el-tag>
          </div>
        </div>
      </template>
      
      <el-descriptions :column="2" border v-if="selectedWorkstation" class="workstation-details">
        <el-descriptions-item label="工位编号" :span="1">
          <span class="detail-value code">{{ selectedWorkstation.code }}</span>
        </el-descriptions-item>
        <el-descriptions-item label="工位名称" :span="1">
          <span class="detail-value">{{ selectedWorkstation.name }}</span>
        </el-descriptions-item>
        <el-descriptions-item label="位置信息" :span="1">
          <span class="detail-value">{{ selectedWorkstation.location || '未设置' }}</span>
        </el-descriptions-item>
        <el-descriptions-item label="行列位置" :span="1">
          <span class="detail-value position">
            <el-tag type="info" size="small">第{{ selectedWorkstation.row }}排</el-tag>
            <el-tag type="info" size="small" style="margin-left: 8px;">第{{ selectedWorkstation.col }}列</el-tag>
          </span>
        </el-descriptions-item>
        <el-descriptions-item label="当前使用者" :span="1">
          <div v-if="selectedWorkstation.current_user" class="user-info">
            <div class="user-avatar small">
              <span class="avatar-text">{{ selectedWorkstation.current_user?.name?.charAt(0) || '?' }}</span>
            </div>
            <span class="user-name">{{ selectedWorkstation.current_user?.name }}</span>
          </div>
          <span v-else class="detail-value empty">暂无使用者</span>
        </el-descriptions-item>
        <el-descriptions-item label="绑定用户" :span="1">
          <div v-if="selectedWorkstation.bound_user" class="user-info">
            <div class="user-avatar small bound">
              <span class="avatar-text">{{ selectedWorkstation.bound_user?.name?.charAt(0) || '?' }}</span>
            </div>
            <span class="user-name">{{ selectedWorkstation.bound_user?.name }}</span>
          </div>
          <span v-else class="detail-value empty">未绑定用户</span>
        </el-descriptions-item>
        <el-descriptions-item label="状态描述" :span="2">
          <span class="detail-value description">{{ selectedWorkstation.description || '暂无描述信息' }}</span>
        </el-descriptions-item>
      </el-descriptions>
      
      <div class="dialog-actions" style="margin-top: 24px;">
        <el-button 
          v-if="isTeacher && selectedWorkstation?.status === 'occupied' && selectedWorkstation?.current_user_id"
          type="warning"
          @click="handleForceCheckOut"
          class="force-checkout-btn"
        >
          <el-icon><UserRemove /></el-icon>
          强制签退
        </el-button>
        <el-button @click="workstationDialogVisible = false" class="close-btn">关闭</el-button>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { 
  Refresh, Plus, UserRemove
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

const workstationGrid = computed<(WorkStation | undefined)[][]>(() => {
  const grid: (WorkStation | undefined)[][] = []
  const rows = 8
  const cols = 5
  
  for (let i = 0; i < rows; i++) {
    const row: (WorkStation | undefined)[] = []
    for (let j = 0; j < cols; j++) {
      const ws = workstations.value.find(w => w.row === i + 1 && w.col === j + 1)
      row.push(ws)
    }
    grid.push(row)
  }
  
  return grid
})

const getPercentage = (value: number, total: number): number => {
  if (total === 0) return 0
  return Math.round((value / total) * 100)
}

const getCardClass = (ws: WorkStation) => {
  return {
    'card-available': ws.status === 'available',
    'card-occupied': ws.status === 'occupied',
    'card-maintenance': ws.status === 'maintenance',
    'card-inactive': !ws.is_active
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
    const [wsResponse, statusResponse] = await Promise.all([
      workstationApi.getWorkstations(),
      workstationApi.getWorkstationsStatus()
    ])
    
    workstations.value = wsResponse.data
    
    workstations.value.sort((a, b) => {
      const rowCompare = (a.row || 0) - (b.row || 0)
      if (rowCompare !== 0) return rowCompare
      return (a.col || 0) - (b.col || 0)
    })
    
    statusData.value = statusResponse.data
  } catch (error: any) {
    console.error('获取工位状态失败:', error)
    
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
  padding: 0 20px;
}

/* 页面头部 */
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 28px;
  padding: 20px 0;
}

.page-title {
  display: flex;
  align-items: center;
  gap: 12px;
  margin: 0;
  font-size: 26px;
  font-weight: 700;
  color: #1a1a2e;
  letter-spacing: -0.5px;
}

.title-icon {
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 12px;
  padding: 8px;
  color: white;
}

.title-icon svg {
  width: 24px;
  height: 24px;
}

.header-actions {
  display: flex;
  gap: 12px;
}

.refresh-btn, .init-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 20px;
  border-radius: 10px;
  font-weight: 600;
  font-size: 14px;
  border: none;
  transition: all 0.3s ease;
}

.refresh-btn {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.refresh-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 20px rgba(102, 126, 234, 0.4);
}

.init-btn {
  background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
}

.init-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 20px rgba(17, 153, 142, 0.4);
}

.btn-icon {
  font-size: 18px;
}

/* 统计卡片 */
.stats-section {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
  margin-bottom: 32px;
}

.stat-card {
  background: white;
  border-radius: 16px;
  padding: 24px;
  display: flex;
  align-items: center;
  gap: 16px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  transition: all 0.3s ease;
  position: relative;
  overflow: hidden;
}

.stat-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  width: 4px;
  height: 100%;
}

.stat-card.total::before {
  background: linear-gradient(180deg, #667eea 0%, #764ba2 100%);
}

.stat-card.available::before {
  background: linear-gradient(180deg, #11998e 0%, #38ef7d 100%);
}

.stat-card.occupied::before {
  background: linear-gradient(180deg, #f093fb 0%, #f5576c 100%);
}

.stat-card.maintenance::before {
  background: linear-gradient(180deg, #fa709a 0%, #fee140 100%);
}

.stat-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 12px 32px rgba(0, 0, 0, 0.12);
}

.stat-icon-wrapper {
  width: 56px;
  height: 56px;
  border-radius: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.stat-card.total .stat-icon-wrapper {
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.15) 0%, rgba(118, 75, 162, 0.15) 100%);
  color: #667eea;
}

.stat-card.available .stat-icon-wrapper {
  background: linear-gradient(135deg, rgba(17, 153, 142, 0.15) 0%, rgba(56, 239, 125, 0.15) 100%);
  color: #11998e;
}

.stat-card.occupied .stat-icon-wrapper {
  background: linear-gradient(135deg, rgba(240, 147, 251, 0.15) 0%, rgba(245, 87, 108, 0.15) 100%);
  color: #f5576c;
}

.stat-card.maintenance .stat-icon-wrapper {
  background: linear-gradient(135deg, rgba(250, 112, 154, 0.15) 0%, rgba(254, 225, 64, 0.15) 100%);
  color: #fa709a;
}

.stat-icon-wrapper svg {
  width: 28px;
  height: 28px;
}

.stat-info {
  flex: 1;
}

.stat-label {
  font-size: 14px;
  color: #909399;
  margin: 0 0 6px 0;
  font-weight: 500;
}

.stat-value {
  font-size: 32px;
  font-weight: 700;
  margin: 0;
  line-height: 1;
}

.stat-card.total .stat-value {
  color: #667eea;
}

.stat-card.available .stat-value {
  color: #11998e;
}

.stat-card.occupied .stat-value {
  color: #f5576c;
}

.stat-card.maintenance .stat-value {
  color: #fa709a;
}

.stat-bar {
  width: 100%;
  height: 4px;
  background: #f0f0f0;
  border-radius: 2px;
  margin-top: 12px;
  overflow: hidden;
}

.bar-fill {
  height: 100%;
  border-radius: 2px;
  transition: width 0.5s ease;
}

.stat-card.available .bar-fill {
  background: linear-gradient(90deg, #11998e 0%, #38ef7d 100%);
}

.stat-card.occupied .bar-fill {
  background: linear-gradient(90deg, #f093fb 0%, #f5576c 100%);
}

.stat-card.maintenance .bar-fill {
  background: linear-gradient(90deg, #fa709a 0%, #fee140 100%);
}

/* 实验室区域 */
.lab-section {
  background: white;
  border-radius: 20px;
  padding: 28px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  padding-bottom: 20px;
  border-bottom: 2px solid #f0f2f5;
}

.section-title {
  margin: 0;
  font-size: 20px;
  font-weight: 700;
  color: #1a1a2e;
}

.legend-section {
  display: flex;
  gap: 24px;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 16px;
  border-radius: 20px;
  transition: all 0.3s ease;
}

.legend-item.available {
  background: rgba(17, 153, 142, 0.08);
}

.legend-item.occupied {
  background: rgba(245, 87, 108, 0.08);
}

.legend-item.maintenance {
  background: rgba(250, 112, 154, 0.08);
}

.legend-dot {
  width: 28px;
  height: 28px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 4px;
}

.legend-item.available .legend-dot {
  background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
  color: white;
}

.legend-item.occupied .legend-dot {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
  color: white;
}

.legend-item.maintenance .legend-dot {
  background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);
  color: white;
}

.legend-dot svg {
  width: 18px;
  height: 18px;
}

.legend-text {
  font-size: 14px;
  font-weight: 600;
  color: #606266;
}

/* 实验室容器 */
.lab-container {
  position: relative;
}

.lab-floor {
  background: linear-gradient(180deg, #f8f9fa 0%, #e9ecef 100%);
  border-radius: 16px;
  padding: 24px;
  position: relative;
}

.lab-entrance {
  display: flex;
  justify-content: flex-end;
  margin-bottom: 16px;
  padding-right: 40px;
}

.entrance-sign {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6px;
  padding: 12px 24px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 12px;
  color: white;
  font-weight: 600;
  font-size: 14px;
}

.entrance-sign svg {
  width: 28px;
  height: 28px;
}

/* 列标签 */
.column-labels {
  display: grid;
  grid-template-columns: auto repeat(5, 1fr);
  gap: 16px;
  margin-bottom: 12px;
  padding-left: 60px;
}

.column-label {
  display: flex;
  justify-content: center;
  align-items: center;
}

.label-text {
  font-size: 13px;
  font-weight: 600;
  color: #909399;
  background: white;
  padding: 6px 16px;
  border-radius: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}

/* 工位区域 */
.workstation-area {
  display: flex;
  gap: 16px;
}

.workstation-grid {
  display: grid;
  grid-template-columns: auto repeat(5, 1fr);
  gap: 16px;
  flex: 1;
  align-items: center;
}

.row-label {
  display: flex;
  justify-content: flex-end;
  align-items: center;
  min-width: 60px;
}

.workstation-slot {
  aspect-ratio: 1;
  min-width: 100px;
  min-height: 100px;
}

/* 工位卡片 */
.workstation-card {
  width: 100%;
  height: 100%;
  background: white;
  border-radius: 16px;
  padding: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
  position: relative;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: space-between;
  border: 2px solid transparent;
}

.card-available {
  background: linear-gradient(135deg, #f0fdf4 0%, #dcfce7 100%);
  border-color: rgba(16, 185, 129, 0.4);
}

.card-occupied {
  background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%);
  border-color: rgba(245, 158, 11, 0.4);
}

.card-maintenance {
  background: linear-gradient(135deg, #fee2e2 0%, #fecaca 100%);
  border-color: rgba(239, 68, 68, 0.4);
}

.card-inactive {
  opacity: 0.5;
  cursor: not-allowed;
}

.workstation-card:hover {
  transform: translateY(-6px) scale(1.02);
  box-shadow: 0 16px 40px rgba(0, 0, 0, 0.15);
  z-index: 10;
}

.card-available:hover {
  border-color: #10b981;
  box-shadow: 0 16px 40px rgba(16, 185, 129, 0.25);
}

.card-occupied:hover {
  border-color: #f59e0b;
  box-shadow: 0 16px 40px rgba(245, 158, 11, 0.25);
}

.card-maintenance:hover {
  border-color: #ef4444;
  box-shadow: 0 16px 40px rgba(239, 68, 68, 0.25);
}

/* 工位显示器 */
.workstation-top {
  display: flex;
  justify-content: center;
  align-items: flex-end;
  width: 100%;
}

.workstation-monitor {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.monitor-screen {
  width: 50px;
  height: 32px;
  background: linear-gradient(180deg, #374151 0%, #1f2937 100%);
  border-radius: 6px 6px 2px 2px;
  position: relative;
  border: 3px solid #6b7280;
}

.monitor-screen::before {
  content: '';
  position: absolute;
  top: 4px;
  left: 4px;
  right: 4px;
  bottom: 4px;
  background: linear-gradient(135deg, #06b6d4 0%, #0891b2 100%);
  border-radius: 2px;
  opacity: 0.6;
}

.card-occupied .monitor-screen::before {
  background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
}

.card-maintenance .monitor-screen::before {
  background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
}

.monitor-stand {
  width: 24px;
  height: 6px;
  background: #6b7280;
  border-radius: 0 0 4px 4px;
}

.monitor-stand::after {
  content: '';
  position: absolute;
  width: 32px;
  height: 4px;
  background: #6b7280;
  border-radius: 2px;
  margin-top: 2px;
  left: 50%;
  transform: translateX(-50%);
}

/* 工位桌面 */
.workstation-desk {
  width: 70px;
  height: 6px;
  background: linear-gradient(180deg, #a78bfa 0%, #8b5cf6 100%);
  border-radius: 2px;
  box-shadow: 0 2px 6px rgba(139, 92, 246, 0.3);
}

/* 工位椅子 */
.workstation-bottom {
  display: flex;
  justify-content: center;
  width: 100%;
}

.workstation-chair {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.chair-back {
  width: 36px;
  height: 18px;
  border-radius: 6px 6px 0 0;
  margin-bottom: 2px;
}

.chair-seat {
  width: 40px;
  height: 8px;
  border-radius: 2px;
}

.chair-legs {
  width: 20px;
  height: 4px;
  background: #4b5563;
  border-radius: 0 0 2px 2px;
  position: relative;
}

.chair-legs::before,
.chair-legs::after {
  content: '';
  position: absolute;
  width: 4px;
  height: 6px;
  background: #4b5563;
  bottom: -6px;
}

.chair-legs::before {
  left: 2px;
}

.chair-legs::after {
  right: 2px;
}

.workstation-chair.available .chair-back,
.workstation-chair.available .chair-seat {
  background: linear-gradient(180deg, #10b981 0%, #059669 100%);
}

.workstation-chair.occupied .chair-back,
.workstation-chair.occupied .chair-seat {
  background: linear-gradient(180deg, #f59e0b 0%, #d97706 100%);
}

.workstation-chair.maintenance .chair-back,
.workstation-chair.maintenance .chair-seat {
  background: linear-gradient(180deg, #ef4444 0%, #dc2626 100%);
}

/* 工位信息 */
.workstation-info {
  position: absolute;
  top: 8px;
  left: 8px;
  right: 8px;
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
}

.workstation-code {
  font-size: 11px;
  font-weight: 700;
  color: #374151;
  background: rgba(255, 255, 255, 0.9);
  padding: 3px 8px;
  border-radius: 6px;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.1);
}

.workstation-status-badge {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 3px 8px;
  border-radius: 20px;
  font-size: 10px;
  font-weight: 600;
}

.workstation-status-badge.available {
  background: rgba(16, 185, 129, 0.15);
  color: #059669;
}

.workstation-status-badge.occupied {
  background: rgba(245, 158, 11, 0.15);
  color: #d97706;
}

.workstation-status-badge.maintenance {
  background: rgba(239, 68, 68, 0.15);
  color: #dc2626;
}

.status-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
}

.workstation-status-badge.available .status-dot {
  background: #10b981;
  animation: pulse-available 2s infinite;
}

.workstation-status-badge.occupied .status-dot {
  background: #f59e0b;
  animation: pulse-occupied 2s infinite;
}

.workstation-status-badge.maintenance .status-dot {
  background: #ef4444;
  animation: pulse-maintenance 2s infinite;
}

@keyframes pulse-available {
  0%, 100% {
    box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.4);
  }
  50% {
    box-shadow: 0 0 0 4px rgba(16, 185, 129, 0);
  }
}

@keyframes pulse-occupied {
  0%, 100% {
    box-shadow: 0 0 0 0 rgba(245, 158, 11, 0.4);
  }
  50% {
    box-shadow: 0 0 0 4px rgba(245, 158, 11, 0);
  }
}

@keyframes pulse-maintenance {
  0%, 100% {
    box-shadow: 0 0 0 0 rgba(239, 68, 68, 0.4);
  }
  50% {
    box-shadow: 0 0 0 4px rgba(239, 68, 68, 0);
  }
}

/* 悬停覆盖层 */
.workstation-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  border-radius: 16px;
  opacity: 0;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  justify-content: center;
}

.workstation-card:hover .workstation-overlay {
  opacity: 1;
}

.workstation-overlay.available {
  background: rgba(16, 185, 129, 0.9);
}

.workstation-overlay.occupied {
  background: rgba(245, 158, 11, 0.9);
}

.workstation-overlay.maintenance {
  background: rgba(239, 68, 68, 0.9);
}

.overlay-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  color: white;
}

.overlay-icon {
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.overlay-icon svg {
  width: 36px;
  height: 36px;
}

.user-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.3);
  display: flex;
  align-items: center;
  justify-content: center;
  border: 2px solid rgba(255, 255, 255, 0.5);
}

.user-avatar .avatar-text {
  font-size: 18px;
  font-weight: 700;
  color: white;
}

.overlay-text {
  font-size: 14px;
  font-weight: 600;
}

/* 空工位 */
.workstation-empty {
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.03);
  border: 2px dashed #d1d5db;
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.empty-label {
  font-size: 14px;
  color: #9ca3af;
  font-weight: 500;
}

/* 走廊 */
.lab-corridor {
  height: 20px;
  margin: 8px 0;
  display: flex;
  align-items: center;
  justify-content: center;
}

.corridor-line {
  width: 100%;
  height: 2px;
  background: repeating-linear-gradient(
    90deg,
    #94a3b8 0px,
    #94a3b8 20px,
    transparent 20px,
    transparent 30px
  );
}

/* 底部墙壁 */
.lab-wall {
  height: 16px;
  background: linear-gradient(180deg, #cbd5e1 0%, #94a3b8 100%);
  border-radius: 0 0 16px 16px;
  margin: 0 -24px -24px -24px;
}

.wall-pattern {
  width: 100%;
  height: 100%;
  background: repeating-linear-gradient(
    90deg,
    transparent 0px,
    transparent 40px,
    rgba(255, 255, 255, 0.1) 40px,
    rgba(255, 255, 255, 0.1) 42px
  );
}

/* 对话框样式 */
.workstation-dialog :deep(.el-dialog) {
  border-radius: 20px;
  overflow: hidden;
}

.dialog-header {
  display: flex;
  align-items: center;
  gap: 16px;
}

.header-icon {
  width: 48px;
  height: 48px;
  border-radius: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 10px;
}

.header-icon.available {
  background: linear-gradient(135deg, rgba(17, 153, 142, 0.15) 0%, rgba(56, 239, 125, 0.15) 100%);
  color: #11998e;
}

.header-icon.occupied {
  background: linear-gradient(135deg, rgba(240, 147, 251, 0.15) 0%, rgba(245, 87, 108, 0.15) 100%);
  color: #f5576c;
}

.header-icon.maintenance {
  background: linear-gradient(135deg, rgba(250, 112, 154, 0.15) 0%, rgba(254, 225, 64, 0.15) 100%);
  color: #fa709a;
}

.header-icon svg {
  width: 28px;
  height: 28px;
}

.header-info {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.header-title {
  font-size: 20px;
  font-weight: 700;
  color: #1a1a2e;
}

.workstation-details {
  margin-top: 16px;
}

.workstation-details :deep(.el-descriptions__label) {
  font-weight: 600;
  color: #606266;
  background: #f8f9fa;
}

.workstation-details :deep(.el-descriptions__content) {
  color: #1a1a2e;
}

.detail-value {
  font-size: 14px;
  font-weight: 500;
}

.detail-value.code {
  font-family: 'Consolas', 'Monaco', monospace;
  color: #667eea;
  font-weight: 700;
}

.detail-value.empty {
  color: #909399;
  font-style: italic;
}

.detail-value.description {
  color: #606266;
  line-height: 1.6;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 10px;
}

.user-avatar.small {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.user-avatar.small:not(.bound) {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.user-avatar.small.bound {
  background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
}

.user-avatar.small .avatar-text {
  font-size: 14px;
  font-weight: 700;
  color: white;
}

.user-name {
  font-size: 14px;
  font-weight: 600;
  color: #1a1a2e;
}

.dialog-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}

.force-checkout-btn {
  display: flex;
  align-items: center;
  gap: 6px;
}

.close-btn {
  padding: 10px 24px;
}

/* 响应式设计 */
@media (max-width: 1200px) {
  .stats-section {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .workstation-slot {
    min-width: 80px;
    min-height: 80px;
  }
}

@media (max-width: 768px) {
  .stats-section {
    grid-template-columns: 1fr;
  }
  
  .page-header {
    flex-direction: column;
    gap: 16px;
    align-items: flex-start;
  }
  
  .section-header {
    flex-direction: column;
    gap: 16px;
    align-items: flex-start;
  }
  
  .legend-section {
    flex-wrap: wrap;
  }
  
  .workstation-grid {
    grid-template-columns: auto repeat(3, 1fr);
  }
  
  .workstation-slot {
    min-width: 70px;
    min-height: 70px;
  }
}
</style>