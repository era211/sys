<template>
  <div class="attendance-container">
    <div class="page-header">
      <h2 class="page-title">考勤管理</h2>
    </div>

    <el-row :gutter="20">
      <el-col :xs="24" :sm="24" :md="8" :lg="8">
        <el-card class="check-card" shadow="hover">
          <template #header>
            <div class="card-header">
              <span>今日考勤状态</span>
            </div>
          </template>
          
          <div class="check-status" v-if="todayAttendance">
            <div class="workstation-info" v-if="todayAttendance.workstation">
              <el-tag type="primary" size="large">
                <el-icon><OfficeBuilding /></el-icon>
                {{ todayAttendance.workstation.code }} - {{ todayAttendance.workstation.name }}
              </el-tag>
            </div>
            
            <el-divider />
            
            <div class="status-item">
              <div class="status-icon checked-in">
                <el-icon :size="24"><Checked /></el-icon>
              </div>
              <div class="status-info">
                <p class="status-label">签到时间</p>
                <p class="status-time">{{ formatTime(todayAttendance.check_in_time) }}</p>
              </div>
            </div>
            <el-divider />
            <div class="status-item">
              <div class="status-icon" :class="todayAttendance.check_out_time ? 'checked-out' : 'pending'">
                <el-icon :size="24"><Close /></el-icon>
              </div>
              <div class="status-info">
                <p class="status-label">签退时间</p>
                <p class="status-time">{{ todayAttendance.check_out_time ? formatTime(todayAttendance.check_out_time) : '未签退' }}</p>
              </div>
            </div>
            <el-divider v-if="todayAttendance.duration" />
            <div class="duration-item" v-if="todayAttendance.duration">
              <p class="duration-label">今日工作时长</p>
              <p class="duration-value">{{ todayAttendance.duration.toFixed(2) }} 小时</p>
            </div>
          </div>
          
          <div v-else class="not-checked-in">
            <el-empty description="今日尚未签到" :image-size="80" />
            <div class="bound-workstation-info" v-if="currentStatus.bound_workstation">
              <el-tag type="success">
                <el-icon><OfficeBuilding /></el-icon>
                已绑定工位: {{ currentStatus.bound_workstation.code }} - {{ currentStatus.bound_workstation.name }}
              </el-tag>
              <p class="tip-text">签到时将自动使用绑定的工位</p>
            </div>
          </div>
          
          <div class="check-buttons">
            <el-button
              type="primary"
              size="large"
              :loading="checkLoading"
              @click="handleCheckIn"
              :disabled="isCheckedIn"
            >
              <el-icon><Checked /></el-icon>
              签到
            </el-button>
            <el-button
              type="success"
              size="large"
              :loading="checkLoading"
              @click="handleCheckOut"
              :disabled="!isCheckedIn || isCheckedOut"
            >
              <el-icon><Close /></el-icon>
              签退
            </el-button>
          </div>
          
          <div class="quick-actions" v-if="!isCheckedIn">
            <el-divider content-position="center">
              <span class="divider-text">工位管理</span>
            </el-divider>
            
            <el-alert 
              v-if="!currentStatus.bound_workstation"
              type="warning"
              :closable="false"
              show-icon
              style="margin-bottom: 16px;"
            >
              <template #title>
                <span>您尚未绑定固定工位</span>
              </template>
              <template #default>
                <p>绑定固定工位后，每次签到将自动使用该工位，无需每次选择。</p>
                <el-button type="primary" size="small" @click="showBindDialog = true" style="margin-top: 8px;">
                  <el-icon><Connection /></el-icon>
                  立即绑定工位
                </el-button>
              </template>
            </el-alert>
            
            <div class="action-buttons">
              <el-button type="primary" link @click="showWorkstationSelect = true">
                <el-icon><Edit /></el-icon>
                选择工位（临时）
              </el-button>
              <el-button 
                v-if="currentStatus.bound_workstation" 
                type="success" 
                link 
                @click="showBindDialog = true"
              >
                <el-icon><Connection /></el-icon>
                更换绑定工位
              </el-button>
              <el-button 
                v-if="currentStatus.bound_workstation" 
                type="warning" 
                link 
                @click="handleUnbindWorkstation"
              >
                <el-icon><Close /></el-icon>
                解绑工位
              </el-button>
            </div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :xs="24" :sm="24" :md="16" :lg="16">
        <el-card class="table-card">
          <template #header>
            <div class="card-header">
              <span>考勤记录</span>
              <el-date-picker
                v-model="dateRange"
                type="daterange"
                range-separator="至"
                start-placeholder="开始日期"
                end-placeholder="结束日期"
                value-format="YYYY-MM-DD"
                @change="handleDateChange"
              />
            </div>
          </template>
          
          <el-table v-loading="loading" :data="attendanceList" stripe>
            <el-table-column prop="date" label="日期" width="120" />
            <el-table-column label="工位" width="140">
              <template #default="scope">
                <span v-if="scope.row.workstation">
                  {{ scope.row.workstation.code }}
                </span>
                <span v-else>-</span>
              </template>
            </el-table-column>
            <el-table-column prop="check_in_time" label="签到时间" width="160">
              <template #default="scope">
                {{ formatTime(scope.row.check_in_time) }}
              </template>
            </el-table-column>
            <el-table-column prop="check_out_time" label="签退时间" width="160">
              <template #default="scope">
                {{ scope.row.check_out_time ? formatTime(scope.row.check_out_time) : '-' }}
              </template>
            </el-table-column>
            <el-table-column prop="duration" label="工作时长" width="100" align="center">
              <template #default="scope">
                <el-tag v-if="scope.row.duration" type="primary" size="small">
                  {{ scope.row.duration.toFixed(2) }}h
                </el-tag>
                <span v-else>-</span>
              </template>
            </el-table-column>
            <el-table-column label="状态" width="100" align="center">
              <template #default="scope">
                <el-tag :type="scope.row.check_out_time ? 'success' : 'warning'" size="small">
                  {{ scope.row.check_out_time ? '已完成' : '进行中' }}
                </el-tag>
              </template>
            </el-table-column>
          </el-table>
          
          <div class="pagination-container">
            <el-pagination
              v-model:current-page="queryParams.page"
              v-model:page-size="queryParams.limit"
              :page-sizes="[10, 20, 50]"
              :total="total"
              layout="total, sizes, prev, pager, next"
              @size-change="fetchData"
              @current-change="fetchData"
            />
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :xs="24" :sm="12" :md="8" :lg="6">
        <el-card class="stat-card" shadow="hover">
          <div class="stat-content">
            <div class="stat-info">
              <p class="stat-label">本月出勤天数</p>
              <p class="stat-value">{{ monthlyStats.attendanceDays }}</p>
            </div>
            <div class="stat-icon calendar-icon">
              <el-icon :size="28"><Calendar /></el-icon>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="12" :md="8" :lg="6">
        <el-card class="stat-card" shadow="hover">
          <div class="stat-content">
            <div class="stat-info">
              <p class="stat-label">本月总工时</p>
              <p class="stat-value">{{ monthlyStats.totalHours }}</p>
            </div>
            <div class="stat-icon clock-icon">
              <el-icon :size="28"><Clock /></el-icon>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="12" :md="8" :lg="6">
        <el-card class="stat-card" shadow="hover">
          <div class="stat-content">
            <div class="stat-info">
              <p class="stat-label">平均日工时</p>
              <p class="stat-value">{{ monthlyStats.avgHours }}</p>
            </div>
            <div class="stat-icon chart-icon">
              <el-icon :size="28"><TrendCharts /></el-icon>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="12" :md="8" :lg="6">
        <el-card class="stat-card" shadow="hover">
          <div class="stat-content">
            <div class="stat-info">
              <p class="stat-label">连续出勤</p>
              <p class="stat-value">{{ monthlyStats.streakDays }}天</p>
            </div>
            <div class="stat-icon fire-icon">
              <el-icon :size="28"><Hot /></el-icon>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-dialog v-model="showWorkstationSelect" title="选择工位" width="600px">
      <el-input
        v-model="workstationSearch"
        placeholder="搜索工位编号或名称"
        style="margin-bottom: 16px;"
        clearable
      >
        <template #prefix>
          <el-icon><Search /></el-icon>
        </template>
      </el-input>
      
      <div class="workstation-select-grid">
        <div
          v-for="ws in filteredWorkstations"
          :key="ws.id"
          class="workstation-select-item"
          :class="{ 
            'selected': selectedWorkstationId === ws.id,
            'disabled': ws.status !== 'available'
          }"
          @click="selectWorkstation(ws)"
        >
          <div class="ws-code">{{ ws.code }}</div>
          <div class="ws-name">{{ ws.name }}</div>
          <div class="ws-status">
            <el-tag :type="ws.status === 'available' ? 'success' : 'info'" size="small">
              {{ ws.status === 'available' ? '空闲' : ws.status === 'occupied' ? '已占用' : '维护中' }}
            </el-tag>
          </div>
        </div>
      </div>
      
      <template #footer>
        <el-button @click="showWorkstationSelect = false">取消</el-button>
        <el-button type="primary" @click="confirmSelectWorkstation" :disabled="!selectedWorkstationId">
          确认选择
        </el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="showBindDialog" title="绑定固定工位" width="600px">
      <p class="dialog-tip">选择一个工位作为您的固定工位，以后签到时将自动使用该工位。</p>
      
      <el-input
        v-model="bindWorkstationSearch"
        placeholder="搜索工位编号或名称"
        style="margin-bottom: 16px;"
        clearable
      >
        <template #prefix>
          <el-icon><Search /></el-icon>
        </template>
      </el-input>
      
      <div class="workstation-select-grid">
        <div
          v-for="ws in filteredBindWorkstations"
          :key="ws.id"
          class="workstation-select-item"
          :class="{ 
            'selected': bindWorkstationId === ws.id,
            'disabled': ws.bound_user && ws.bound_user.id !== userStore.userInfo?.id
          }"
          @click="selectBindWorkstation(ws)"
        >
          <div class="ws-code">{{ ws.code }}</div>
          <div class="ws-name">{{ ws.name }}</div>
          <div class="ws-status">
            <el-tag :type="ws.status === 'available' ? 'success' : 'info'" size="small">
              {{ ws.status === 'available' ? '空闲' : ws.status === 'occupied' ? '使用中' : '维护中' }}
            </el-tag>
          </div>
          <div class="ws-bound" v-if="ws.bound_user">
            <el-tag type="warning" size="small">
              已绑定: {{ ws.bound_user.name }}
            </el-tag>
          </div>
        </div>
      </div>
      
      <template #footer>
        <el-button @click="showBindDialog = false">取消</el-button>
        <el-button type="primary" @click="confirmBindWorkstation" :disabled="!bindWorkstationId">
          确认绑定
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { 
  Checked, Close, Calendar, Clock, TrendCharts, Hot, 
  OfficeBuilding, Edit, Connection, Search
} from '@element-plus/icons-vue'
import { useUserStore } from '../../stores'
import { attendanceApi, workstationApi } from '../../api'
import type { Attendance, WorkStation } from '../../types'

const userStore = useUserStore()

const loading = ref(false)
const checkLoading = ref(false)
const todayAttendance = ref<Attendance | null>(null)
const attendanceList = ref<Attendance[]>([])
const total = ref(0)
const dateRange = ref<string[]>([])

const availableWorkstations = ref<WorkStation[]>([])
const allWorkstations = ref<WorkStation[]>([])
const showWorkstationSelect = ref(false)
const showBindDialog = ref(false)
const selectedWorkstationId = ref<number | null>(null)
const bindWorkstationId = ref<number | null>(null)
const workstationSearch = ref('')
const bindWorkstationSearch = ref('')

const currentStatus = ref({
  is_checked_in: false,
  is_checked_out: false,
  bound_workstation: null as any,
  current_workstation: null as any
})

const queryParams = reactive({
  page: 1,
  limit: 10,
  date_from: '',
  date_to: ''
})

const filteredWorkstations = computed(() => {
  if (!workstationSearch.value) {
    return availableWorkstations.value
  }
  const search = workstationSearch.value.toLowerCase()
  return availableWorkstations.value.filter(ws => 
    ws.code.toLowerCase().includes(search) || 
    ws.name.toLowerCase().includes(search)
  )
})

const filteredBindWorkstations = computed(() => {
  if (!bindWorkstationSearch.value) {
    return allWorkstations.value.filter(ws => ws.is_active && ws.status !== 'maintenance')
  }
  const search = bindWorkstationSearch.value.toLowerCase()
  return allWorkstations.value.filter(ws => 
    ws.is_active && ws.status !== 'maintenance' && (
      ws.code.toLowerCase().includes(search) || 
      ws.name.toLowerCase().includes(search)
    )
  )
})

const isCheckedIn = computed(() => {
  if (todayAttendance.value) {
    return !!todayAttendance.value.check_in_time
  }
  return currentStatus.value.is_checked_in
})

const isCheckedOut = computed(() => {
  if (todayAttendance.value) {
    return !!todayAttendance.value.check_out_time
  }
  return currentStatus.value.is_checked_out
})

const monthlyStats = computed(() => {
  const attendanceDays = attendanceList.value.length
  const totalHours = attendanceList.value.reduce((sum, item) => sum + (item.duration || 0), 0)
  const avgHours = attendanceDays > 0 ? (totalHours / attendanceDays).toFixed(1) : '0'
  
  return {
    attendanceDays,
    totalHours: totalHours.toFixed(1),
    avgHours,
    streakDays: calculateStreak()
  }
})

const formatTime = (time: string) => {
  return new Date(time).toLocaleString('zh-CN')
}

const calculateStreak = () => {
  const dates = attendanceList.value
    .map(item => new Date(item.date))
    .sort((a, b) => b.getTime() - a.getTime())
  
  let streak = 0
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  
  for (let i = 0; i < dates.length; i++) {
    const date = new Date(dates[i])
    date.setHours(0, 0, 0, 0)
    
    const diff = Math.floor((today.getTime() - date.getTime()) / (1000 * 60 * 60 * 24))
    
    if (diff === i || diff === i + 1) {
      streak++
    } else {
      break
    }
  }
  
  return streak
}

const fetchData = async () => {
  loading.value = true
  try {
    const params: any = {
      skip: (queryParams.page - 1) * queryParams.limit,
      limit: queryParams.limit
    }
    if (queryParams.date_from) params.date_from = queryParams.date_from
    if (queryParams.date_to) params.date_to = queryParams.date_to
    
    const response = await attendanceApi.getMyAttendances(params)
    attendanceList.value = response.data
    total.value = response.data.length
  } catch (error) {
    ElMessage.error('获取考勤记录失败')
  } finally {
    loading.value = false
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

const fetchCurrentStatus = async () => {
  try {
    const response = await attendanceApi.getCurrentStatus()
    currentStatus.value = response.data
  } catch {
    // ignore
  }
}

const fetchAvailableWorkstations = async () => {
  try {
    const [available, all] = await Promise.all([
      workstationApi.getAvailableWorkstations(),
      workstationApi.getWorkstations()
    ])
    availableWorkstations.value = available.data
    allWorkstations.value = all.data
  } catch {
    // ignore
  }
}

const handleCheckIn = async () => {
  if (!currentStatus.value.bound_workstation && !selectedWorkstationId.value) {
    showWorkstationSelect.value = true
    return
  }
  
  checkLoading.value = true
  try {
    const data: { workstation_id?: number } = {}
    if (selectedWorkstationId.value) {
      data.workstation_id = selectedWorkstationId.value
    }
    
    await attendanceApi.checkIn(data)
    ElMessage.success('签到成功')
    selectedWorkstationId.value = null
    fetchTodayAttendance()
    fetchCurrentStatus()
    fetchAvailableWorkstations()
    fetchData()
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '签到失败')
  } finally {
    checkLoading.value = false
  }
}

const handleCheckOut = async () => {
  checkLoading.value = true
  try {
    await attendanceApi.checkOut()
    ElMessage.success('签退成功')
    fetchTodayAttendance()
    fetchCurrentStatus()
    fetchAvailableWorkstations()
    fetchData()
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '签退失败')
  } finally {
    checkLoading.value = false
  }
}

const selectWorkstation = (ws: WorkStation) => {
  if (ws.status !== 'available') return
  selectedWorkstationId.value = ws.id
}

const selectBindWorkstation = (ws: WorkStation) => {
  if (ws.bound_user && ws.bound_user.id !== userStore.userInfo?.id) return
  if (ws.status === 'maintenance') return
  bindWorkstationId.value = ws.id
}

const confirmSelectWorkstation = () => {
  if (!selectedWorkstationId.value) return
  showWorkstationSelect.value = false
  handleCheckIn()
}

const confirmBindWorkstation = async () => {
  if (!bindWorkstationId.value) return
  
  try {
    await attendanceApi.bindWorkstation(bindWorkstationId.value)
    ElMessage.success('绑定成功')
    showBindDialog.value = false
    bindWorkstationId.value = null
    fetchCurrentStatus()
    fetchAvailableWorkstations()
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '绑定失败')
  }
}

const handleUnbindWorkstation = async () => {
  try {
    await ElMessageBox.confirm(
      '确定要解绑当前工位吗？',
      '确认解绑',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    await attendanceApi.unbindWorkstation()
    ElMessage.success('解绑成功')
    fetchCurrentStatus()
    fetchAvailableWorkstations()
  } catch (error: any) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.detail || '解绑失败')
    }
  }
}

const handleDateChange = (val: string[]) => {
  if (val && val.length === 2) {
    queryParams.date_from = val[0]
    queryParams.date_to = val[1]
  } else {
    queryParams.date_from = ''
    queryParams.date_to = ''
  }
  queryParams.page = 1
  fetchData()
}

watch(showWorkstationSelect, (val) => {
  if (val) {
    fetchAvailableWorkstations()
    selectedWorkstationId.value = null
    workstationSearch.value = ''
  }
})

watch(showBindDialog, (val) => {
  if (val) {
    fetchAvailableWorkstations()
    bindWorkstationId.value = null
    bindWorkstationSearch.value = ''
  }
})

onMounted(() => {
  fetchTodayAttendance()
  fetchCurrentStatus()
  fetchAvailableWorkstations()
  fetchData()
})
</script>

<style scoped>
.attendance-container {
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

.check-card {
  border-radius: 12px;
  border: none;
}

.check-status {
  padding: 10px 0;
}

.workstation-info {
  text-align: center;
  padding: 10px 0;
}

.workstation-info .el-tag {
  padding: 8px 16px;
  font-size: 14px;
}

.not-checked-in {
  padding: 20px 0;
}

.bound-workstation-info {
  text-align: center;
  margin-top: 16px;
}

.bound-workstation-info .el-tag {
  margin-bottom: 8px;
}

.tip-text {
  font-size: 12px;
  color: #909399;
  margin: 0;
}

.status-item {
  display: flex;
  align-items: center;
  gap: 16px;
}

.status-icon {
  width: 56px;
  height: 56px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.status-icon.checked-in {
  background: linear-gradient(135deg, #67c23a 0%, #85ce61 100%);
  color: #fff;
}

.status-icon.checked-out {
  background: linear-gradient(135deg, #409eff 0%, #66b1ff 100%);
  color: #fff;
}

.status-icon.pending {
  background: #f4f4f5;
  color: #c0c4cc;
}

.status-label {
  font-size: 13px;
  color: #909399;
  margin: 0 0 4px 0;
}

.status-time {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
  margin: 0;
}

.duration-item {
  text-align: center;
}

.duration-label {
  font-size: 13px;
  color: #909399;
  margin: 0 0 8px 0;
}

.duration-value {
  font-size: 24px;
  font-weight: 600;
  color: #409eff;
  margin: 0;
}

.check-buttons {
  display: flex;
  gap: 12px;
  margin-top: 20px;
}

.check-buttons .el-button {
  flex: 1;
}

.quick-actions {
  margin-top: 16px;
}

.divider-text {
  font-size: 13px;
  color: #909399;
}

.action-buttons {
  display: flex;
  justify-content: center;
  gap: 16px;
}

.table-card {
  border-radius: 12px;
  border: none;
}

.pagination-container {
  display: flex;
  justify-content: flex-end;
  padding-top: 20px;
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

.stat-icon {
  width: 56px;
  height: 56px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
}

.calendar-icon {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.clock-icon {
  background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
}

.chart-icon {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
}

.fire-icon {
  background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);
}

.workstation-select-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(140px, 1fr));
  gap: 12px;
  max-height: 400px;
  overflow-y: auto;
  padding: 4px;
}

.workstation-select-item {
  padding: 16px 12px;
  border: 2px solid #e4e7ed;
  border-radius: 8px;
  text-align: center;
  cursor: pointer;
  transition: all 0.2s;
}

.workstation-select-item:hover:not(.disabled) {
  border-color: #409eff;
  background: #ecf5ff;
}

.workstation-select-item.selected {
  border-color: #409eff;
  background: #ecf5ff;
  box-shadow: 0 0 0 2px rgba(64, 158, 255, 0.2);
}

.workstation-select-item.disabled {
  opacity: 0.5;
  cursor: not-allowed;
  background: #f5f7fa;
}

.ws-code {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 4px;
}

.ws-name {
  font-size: 12px;
  color: #606266;
  margin-bottom: 8px;
}

.ws-status, .ws-bound {
  margin-top: 4px;
}

.dialog-tip {
  font-size: 14px;
  color: #606266;
  margin-bottom: 16px;
  padding: 12px;
  background: #f4f4f5;
  border-radius: 8px;
}
</style>