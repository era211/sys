<template>
  <div class="stats-container">
    <div class="page-header">
      <h2 class="page-title">考勤统计</h2>
      <div class="header-actions">
        <el-date-picker
          v-model="dateRange"
          type="daterange"
          range-separator="至"
          start-placeholder="开始日期"
          end-placeholder="结束日期"
          value-format="YYYY-MM-DD"
          style="width: 300px;"
        />
        <el-button type="primary" @click="fetchData" :loading="loading">
          <el-icon><Search /></el-icon>
          查询
        </el-button>
      </div>
    </div>

    <el-tabs v-model="activeTab" class="stats-tabs">
      <el-tab-pane label="按日期统计" name="daily">
        <el-card class="stats-card">
          <el-table v-loading="loading" :data="dailyStats" stripe>
            <el-table-column prop="date" label="日期" width="140" sortable />
            <el-table-column prop="total_users" label="总人数" width="100" align="center" />
            <el-table-column prop="checked_in" label="已签到" width="100" align="center">
              <template #default="scope">
                <el-tag type="primary" size="small">{{ scope.row.checked_in }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="checked_out" label="已签退" width="100" align="center">
              <template #default="scope">
                <el-tag type="success" size="small">{{ scope.row.checked_out }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="total_duration" label="总工时(小时)" width="140" align="center">
              <template #default="scope">
                <span class="duration-text">{{ scope.row.total_duration.toFixed(2) }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="avg_duration" label="平均工时(小时)" width="140" align="center">
              <template #default="scope">
                <span class="avg-text">{{ scope.row.avg_duration.toFixed(2) }}</span>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-tab-pane>

      <el-tab-pane label="按人员统计" name="user">
        <el-card class="stats-card">
          <el-table v-loading="loading" :data="userStats" stripe>
            <el-table-column prop="user_name" label="姓名" width="140" />
            <el-table-column prop="total_days" label="出勤天数" width="120" align="center">
              <template #default="scope">
                <el-tag type="primary" size="small">{{ scope.row.total_days }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="total_duration" label="总工时(小时)" width="140" align="center">
              <template #default="scope">
                <span class="duration-text">{{ scope.row.total_duration.toFixed(2) }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="avg_duration" label="平均工时(小时)" width="140" align="center">
              <template #default="scope">
                <span class="avg-text">{{ scope.row.avg_duration.toFixed(2) }}</span>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="150" fixed="right">
              <template #default="scope">
                <el-button 
                  type="warning" 
                  size="small" 
                  link
                  @click="handleViewUserDetail(scope.row)"
                >
                  查看详情
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-tab-pane>

      <el-tab-pane label="工位使用统计" name="workstation">
        <el-card class="stats-card">
          <el-table v-loading="loading" :data="workstationStats" stripe>
            <el-table-column prop="workstation_code" label="工位编号" width="140" />
            <el-table-column prop="workstation_name" label="工位名称" width="180" />
            <el-table-column prop="total_uses" label="使用次数" width="120" align="center">
              <template #default="scope">
                <el-tag type="primary" size="small">{{ scope.row.total_uses }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="total_duration" label="总使用时长(小时)" width="160" align="center">
              <template #default="scope">
                <span class="duration-text">{{ scope.row.total_duration.toFixed(2) }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="avg_duration" label="平均使用时长(小时)" width="160" align="center">
              <template #default="scope">
                <span class="avg-text">{{ scope.row.avg_duration.toFixed(2) }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="current_user" label="当前使用人" width="120" align="center">
              <template #default="scope">
                <el-tag v-if="scope.row.current_user" type="warning" size="small">
                  {{ scope.row.current_user }}
                </el-tag>
                <span v-else class="text-gray">-</span>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-tab-pane>

      <el-tab-pane label="实时监控" name="monitor">
        <el-card class="stats-card">
          <template #header>
            <div class="card-header">
              <span>当前签到状态</span>
              <el-button type="primary" link @click="fetchMonitorData">
                <el-icon><Refresh /></el-icon>
                刷新
              </el-button>
            </div>
          </template>
          
          <el-table v-loading="monitorLoading" :data="currentAttendances" stripe>
            <el-table-column label="用户" width="140">
              <template #default="scope">
                <div class="user-info">
                  <el-avatar :size="36" class="user-avatar">
                    {{ scope.row.user?.name?.charAt(0) || 'U' }}
                  </el-avatar>
                  <div class="user-detail">
                    <p class="user-name">{{ scope.row.user?.name || '-' }}</p>
                    <p class="user-role">{{ scope.row.user?.role || '-' }}</p>
                  </div>
                </div>
              </template>
            </el-table-column>
            <el-table-column label="工位" width="160">
              <template #default="scope">
                <span v-if="scope.row.workstation">
                  {{ scope.row.workstation.code }} - {{ scope.row.workstation.name }}
                </span>
                <span v-else>-</span>
              </template>
            </el-table-column>
            <el-table-column prop="check_in_time" label="签到时间" width="180">
              <template #default="scope">
                {{ formatTime(scope.row.check_in_time) }}
              </template>
            </el-table-column>
            <el-table-column prop="check_out_time" label="签退时间" width="180">
              <template #default="scope">
                <span v-if="scope.row.check_out_time">
                  {{ formatTime(scope.row.check_out_time) }}
                </span>
                <el-tag v-else type="warning" size="small">进行中</el-tag>
              </template>
            </el-table-column>
            <el-table-column label="当前状态" width="100" align="center">
              <template #default="scope">
                <el-tag :type="scope.row.check_out_time ? 'success' : 'warning'" size="small">
                  {{ scope.row.check_out_time ? '已签退' : '进行中' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="150" fixed="right">
              <template #default="scope">
                <el-button 
                  v-if="!scope.row.check_out_time"
                  type="danger" 
                  size="small" 
                  link
                  @click="handleForceCheckOut(scope.row)"
                >
                  强制签退
                </el-button>
                <span v-else class="text-gray">-</span>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-tab-pane>
    </el-tabs>

    <el-dialog v-model="userDetailVisible" title="用户考勤详情" width="800px">
      <div class="detail-header" v-if="selectedUser">
        <p><strong>姓名：</strong>{{ selectedUser.user_name }}</p>
        <p><strong>统计周期：</strong>{{ dateRangeText }}</p>
      </div>
      
      <el-table v-loading="userDetailLoading" :data="userAttendanceList" stripe>
        <el-table-column prop="date" label="日期" width="140" />
        <el-table-column label="工位" width="160">
          <template #default="scope">
            <span v-if="scope.row.workstation">
              {{ scope.row.workstation.code }}
            </span>
            <span v-else>-</span>
          </template>
        </el-table-column>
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
      </el-table>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Refresh } from '@element-plus/icons-vue'
import { attendanceApi, workstationApi } from '../../api'
import type { 
  DailyAttendanceStats, UserAttendanceStats, WorkStationUsageStats, Attendance 
} from '../../types'

const loading = ref(false)
const monitorLoading = ref(false)
const userDetailLoading = ref(false)
const activeTab = ref('daily')
const dateRange = ref<string[]>([])

const dailyStats = ref<DailyAttendanceStats[]>([])
const userStats = ref<UserAttendanceStats[]>([])
const workstationStats = ref<WorkStationUsageStats[]>([])
const currentAttendances = ref<Attendance[]>([])

const userDetailVisible = ref(false)
const selectedUser = ref<UserAttendanceStats | null>(null)
const userAttendanceList = ref<Attendance[]>([])

const dateRangeText = computed(() => {
  if (dateRange.value && dateRange.value.length === 2) {
    return `${dateRange.value[0]} 至 ${dateRange.value[1]}`
  }
  return '最近30天'
})

const formatTime = (time: string) => {
  return new Date(time).toLocaleString('zh-CN')
}

const fetchData = async () => {
  loading.value = true
  try {
    const params: any = {}
    if (dateRange.value && dateRange.value.length === 2) {
      params.date_from = dateRange.value[0]
      params.date_to = dateRange.value[1]
    }
    
    const [dailyRes, userRes, wsRes] = await Promise.all([
      attendanceApi.getDailyStats(params),
      attendanceApi.getUserStats(params),
      workstationApi.getUsageStats(params)
    ])
    
    dailyStats.value = dailyRes.data
    userStats.value = userRes.data
    workstationStats.value = wsRes.data
  } catch (error) {
    ElMessage.error('获取统计数据失败')
  } finally {
    loading.value = false
  }
}

const fetchMonitorData = async () => {
  monitorLoading.value = true
  try {
    const today = new Date().toISOString().split('T')[0]
    const response = await attendanceApi.getAttendances({
      date_from: today,
      date_to: today
    })
    currentAttendances.value = response.data
  } catch (error) {
    ElMessage.error('获取实时数据失败')
  } finally {
    monitorLoading.value = false
  }
}

const handleViewUserDetail = async (user: UserAttendanceStats) => {
  selectedUser.value = user
  userDetailVisible.value = true
  userDetailLoading.value = true
  
  try {
    const params: any = { user_id: user.user_id }
    if (dateRange.value && dateRange.value.length === 2) {
      params.date_from = dateRange.value[0]
      params.date_to = dateRange.value[1]
    }
    
    const response = await attendanceApi.getAttendances(params)
    userAttendanceList.value = response.data
  } catch (error) {
    ElMessage.error('获取用户详情失败')
  } finally {
    userDetailLoading.value = false
  }
}

const handleForceCheckOut = async (attendance: Attendance) => {
  try {
    await ElMessageBox.confirm(
      `确定要强制签退用户 ${attendance.user?.name} 吗？`,
      '确认强制签退',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    await attendanceApi.forceCheckOut(attendance.user_id!)
    ElMessage.success('强制签退成功')
    fetchMonitorData()
    fetchData()
  } catch (error: any) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.detail || '操作失败')
    }
  }
}

onMounted(() => {
  fetchData()
  fetchMonitorData()
})
</script>

<style scoped>
.stats-container {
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
  gap: 12px;
  align-items: center;
}

.stats-tabs {
  background: #fff;
  border-radius: 12px;
  padding: 0 20px;
}

.stats-card {
  border: none;
  box-shadow: none;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.duration-text {
  font-weight: 600;
  color: #409eff;
}

.avg-text {
  font-weight: 600;
  color: #67c23a;
}

.text-gray {
  color: #909399;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.user-avatar {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  font-weight: 600;
}

.user-detail {
  display: flex;
  flex-direction: column;
}

.user-name {
  font-size: 14px;
  font-weight: 600;
  color: #303133;
  margin: 0;
}

.user-role {
  font-size: 12px;
  color: #909399;
  margin: 0;
  text-transform: capitalize;
}

.detail-header {
  margin-bottom: 16px;
  padding: 12px;
  background: #f4f4f5;
  border-radius: 8px;
}

.detail-header p {
  margin: 4px 0;
  font-size: 14px;
}
</style>