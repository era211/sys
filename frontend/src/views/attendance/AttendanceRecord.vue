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
          
          <el-empty v-else description="今日尚未签到" />
          
          <div class="check-buttons">
            <el-button
              type="primary"
              size="large"
              :loading="checkLoading"
              @click="handleCheckIn"
              :disabled="todayAttendance?.check_in_time"
            >
              <el-icon><Checked /></el-icon>
              签到
            </el-button>
            <el-button
              type="success"
              size="large"
              :loading="checkLoading"
              @click="handleCheckOut"
              :disabled="!todayAttendance?.check_in_time || todayAttendance?.check_out_time"
            >
              <el-icon><Close /></el-icon>
              签退
            </el-button>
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
            <el-table-column prop="check_in_time" label="签到时间" width="180">
              <template #default="scope">
                {{ formatTime(scope.row.check_in_time) }}
              </template>
            </el-table-column>
            <el-table-column prop="check_out_time" label="签退时间" width="180">
              <template #default="scope">
                {{ scope.row.check_out_time ? formatTime(scope.row.check_out_time) : '-' }}
              </template>
            </el-table-column>
            <el-table-column prop="duration" label="工作时长" width="120" align="center">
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
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Checked, Close, Calendar, Clock, TrendCharts, Hot } from '@element-plus/icons-vue'
import { useUserStore } from '../../stores'
import { attendanceApi } from '../../api'
import type { Attendance } from '../../types'

const userStore = useUserStore()

const loading = ref(false)
const checkLoading = ref(false)
const todayAttendance = ref<Attendance | null>(null)
const attendanceList = ref<Attendance[]>([])
const total = ref(0)
const dateRange = ref<string[]>([])

const queryParams = reactive({
  page: 1,
  limit: 10,
  date_from: '',
  date_to: ''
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

const handleCheckIn = async () => {
  checkLoading.value = true
  try {
    await attendanceApi.checkIn()
    ElMessage.success('签到成功')
    fetchTodayAttendance()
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
    fetchData()
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '签退失败')
  } finally {
    checkLoading.value = false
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

onMounted(() => {
  fetchTodayAttendance()
  fetchData()
})
</script>

<style scoped>
.attendance-container {
  max-width: 1400px;
}

.check-card {
  border-radius: 12px;
  border: none;
}

.check-status {
  padding: 10px 0;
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
</style>