<template>
  <div class="usage-record-container">
    <div class="page-header">
      <h2 class="page-title">使用记录</h2>
    </div>

    <el-card class="stats-card">
      <template #header>
        <div class="stats-header">
          <h4>使用统计</h4>
          <el-date-picker
            v-model="statsDateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            :shortcuts="shortcuts"
            style="width: 240px"
            @change="fetchStats"
          />
        </div>
      </template>
      <el-row :gutter="20">
        <el-col :span="4">
          <div class="stat-item">
            <div class="stat-icon cpu">
              <el-icon :size="24"><Cpu /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ usageStats.total_cpu_hours.toFixed(1) }}</div>
              <div class="stat-label">CPU 使用时长 (小时)</div>
            </div>
          </div>
        </el-col>
        <el-col :span="4">
          <div class="stat-item">
            <div class="stat-icon gpu">
              <el-icon :size="24"><Monitor /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ usageStats.total_gpu_hours.toFixed(1) }}</div>
              <div class="stat-label">GPU 使用时长 (小时)</div>
            </div>
          </div>
        </el-col>
        <el-col :span="4">
          <div class="stat-item">
            <div class="stat-icon memory">
              <el-icon :size="24"><Coin /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ usageStats.total_memory_gb_hours.toFixed(1) }}</div>
              <div class="stat-label">内存使用 (GB·小时)</div>
            </div>
          </div>
        </el-col>
        <el-col :span="4">
          <div class="stat-item">
            <div class="stat-icon storage">
              <el-icon :size="24"><Box /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ usageStats.total_storage_tb_hours.toFixed(2) }}</div>
              <div class="stat-label">存储使用 (TB·小时)</div>
            </div>
          </div>
        </el-col>
        <el-col :span="4">
          <div class="stat-item">
            <div class="stat-icon network">
              <el-icon :size="24"><Connection /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ (usageStats.total_upload_gb + usageStats.total_download_gb).toFixed(2) }}</div>
              <div class="stat-label">网络流量 (GB)</div>
            </div>
          </div>
        </el-col>
        <el-col :span="4">
          <div class="stat-item">
            <div class="stat-icon task">
              <el-icon :size="24"><Document /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ usageStats.total_records }}</div>
              <div class="stat-label">记录数</div>
            </div>
          </div>
        </el-col>
      </el-row>
    </el-card>

    <el-card class="filter-card">
      <el-form :inline="true" :model="queryParams">
        <el-form-item label="服务器">
          <el-select v-model="queryParams.server_id" placeholder="全部服务器" clearable>
            <el-option 
              v-for="server in servers" 
              :key="server.id" 
              :label="server.name" 
              :value="server.id" 
            />
          </el-select>
        </el-form-item>
        <el-form-item label="日期范围">
          <el-date-picker
            v-model="queryParams.dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            value-format="YYYY-MM-DD"
            style="width: 240px"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="fetchRecords">
            <el-icon><Search /></el-icon>
            搜索
          </el-button>
          <el-button text @click="resetQuery">
            重置
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-table :data="usageRecords" style="width: 100%" v-loading="loading" stripe>
      <el-table-column prop="record_date" label="日期" width="120">
        <template #default="scope">
          {{ formatDate(scope.row.record_date) }}
        </template>
      </el-table-column>
      <el-table-column prop="server.name" label="服务器" width="150">
        <template #default="scope">
          {{ scope.row.server?.name || '-' }}
        </template>
      </el-table-column>
      <el-table-column prop="user.name" label="用户" width="100">
        <template #default="scope">
          {{ scope.row.user?.name || '-' }}
        </template>
      </el-table-column>
      <el-table-column prop="task.name" label="关联任务" width="180">
        <template #default="scope">
          {{ scope.row.task?.name || '-' }}
        </template>
      </el-table-column>
      <el-table-column prop="cpu_usage_hours" label="CPU使用" width="120" align="right">
        <template #default="scope">
          {{ scope.row.cpu_usage_hours.toFixed(1) }} 小时
        </template>
      </el-table-column>
      <el-table-column prop="gpu_usage_hours" label="GPU使用" width="120" align="right">
        <template #default="scope">
          {{ scope.row.gpu_usage_hours.toFixed(1) }} 小时
        </template>
      </el-table-column>
      <el-table-column prop="memory_usage_gb_hours" label="内存使用" width="140" align="right">
        <template #default="scope">
          {{ scope.row.memory_usage_gb_hours.toFixed(1) }} GB·小时
        </template>
      </el-table-column>
      <el-table-column prop="peak_cpu_percent" label="CPU峰值" width="100" align="right">
        <template #default="scope">
          <el-progress 
            :percentage="scope.row.peak_cpu_percent || 0" 
            :stroke-width="16"
            :show-text="false"
            style="width: 80px"
          />
          <span class="progress-value">{{ (scope.row.peak_cpu_percent || 0).toFixed(0) }}%</span>
        </template>
      </el-table-column>
      <el-table-column prop="peak_memory_percent" label="内存峰值" width="100" align="right">
        <template #default="scope">
          <el-progress 
            :percentage="scope.row.peak_memory_percent || 0" 
            :stroke-width="16"
            :show-text="false"
            style="width: 80px"
          />
          <span class="progress-value">{{ (scope.row.peak_memory_percent || 0).toFixed(0) }}%</span>
        </template>
      </el-table-column>
      <el-table-column prop="peak_gpu_percent" label="GPU峰值" width="100" align="right">
        <template #default="scope">
          <el-progress 
            :percentage="scope.row.peak_gpu_percent || 0" 
            :stroke-width="16"
            :show-text="false"
            style="width: 80px"
          />
          <span class="progress-value">{{ (scope.row.peak_gpu_percent || 0).toFixed(0) }}%</span>
        </template>
      </el-table-column>
      <el-table-column prop="cost_estimate" label="预估费用" width="100" align="right">
        <template #default="scope">
          <span v-if="scope.row.cost_estimate !== null && scope.row.cost_estimate !== undefined">
            ¥{{ scope.row.cost_estimate.toFixed(2) }}
          </span>
          <span v-else>-</span>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="80" fixed="right">
        <template #default="scope">
          <el-button type="primary" text @click="handleView(scope.row)">
            详情
          </el-button>
        </template>
      </el-table-column>
    </el-table>

    <div class="pagination-container" v-if="usageRecords.length > 0">
      <el-pagination
        v-model:current-page="queryParams.page"
        v-model:page-size="queryParams.limit"
        :page-sizes="[10, 20, 50, 100]"
        :total="total"
        layout="total, sizes, prev, pager, next"
        @size-change="fetchRecords"
        @current-change="fetchRecords"
      />
    </div>

    <el-empty v-if="usageRecords.length === 0 && !loading" description="暂无使用记录" />

    <el-dialog v-model="detailDialogVisible" title="使用记录详情" width="700px">
      <div v-if="selectedRecord" class="record-detail">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="日期">{{ formatDate(selectedRecord.record_date) }}</el-descriptions-item>
          <el-descriptions-item label="服务器">{{ selectedRecord.server?.name || '-' }}</el-descriptions-item>
          <el-descriptions-item label="用户">{{ selectedRecord.user?.name || '-' }}</el-descriptions-item>
          <el-descriptions-item label="关联任务">{{ selectedRecord.task?.name || '-' }}</el-descriptions-item>
        </el-descriptions>

        <el-divider>资源使用详情</el-divider>
        <el-descriptions :column="3" border>
          <el-descriptions-item label="CPU使用时长">
            {{ selectedRecord.cpu_usage_hours.toFixed(1) }} 小时
          </el-descriptions-item>
          <el-descriptions-item label="GPU使用时长">
            {{ selectedRecord.gpu_usage_hours.toFixed(1) }} 小时
          </el-descriptions-item>
          <el-descriptions-item label="内存使用">
            {{ selectedRecord.memory_usage_gb_hours.toFixed(1) }} GB·小时
          </el-descriptions-item>
          <el-descriptions-item label="存储使用">
            {{ selectedRecord.storage_usage_tb_hours.toFixed(2) }} TB·小时
          </el-descriptions-item>
          <el-descriptions-item label="上传流量">
            {{ selectedRecord.network_upload_gb.toFixed(2) }} GB
          </el-descriptions-item>
          <el-descriptions-item label="下载流量">
            {{ selectedRecord.network_download_gb.toFixed(2) }} GB
          </el-descriptions-item>
        </el-descriptions>

        <el-divider>峰值使用</el-divider>
        <el-row :gutter="20">
          <el-col :span="8">
            <div class="peak-item">
              <div class="peak-label">CPU峰值</div>
              <el-progress 
                :percentage="selectedRecord.peak_cpu_percent || 0" 
                :stroke-width="16"
              />
            </div>
          </el-col>
          <el-col :span="8">
            <div class="peak-item">
              <div class="peak-label">内存峰值</div>
              <el-progress 
                :percentage="selectedRecord.peak_memory_percent || 0" 
                :stroke-width="16"
              />
            </div>
          </el-col>
          <el-col :span="8">
            <div class="peak-item">
              <div class="peak-label">GPU峰值</div>
              <el-progress 
                :percentage="selectedRecord.peak_gpu_percent || 0" 
                :stroke-width="16"
              />
            </div>
          </el-col>
        </el-row>

        <el-divider v-if="selectedRecord.cost_estimate !== null && selectedRecord.cost_estimate !== undefined">费用预估</el-divider>
        <div v-if="selectedRecord.cost_estimate !== null && selectedRecord.cost_estimate !== undefined" class="cost-estimate">
          <span class="cost-value">¥{{ selectedRecord.cost_estimate.toFixed(2) }}</span>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Search, Cpu, Monitor, Coin, Box, Connection, Document } from '@element-plus/icons-vue'
import { usageRecordApi, serverApi } from '../../api'
import type { UsageRecord, UsageStats, Server } from '../../types'

const loading = ref(false)
const usageRecords = ref<UsageRecord[]>([])
const servers = ref<Server[]>([])
const total = ref(0)
const detailDialogVisible = ref(false)
const selectedRecord = ref<UsageRecord | null>(null)
const statsDateRange = ref<string[]>([])

const usageStats = reactive<UsageStats>({
  total_cpu_hours: 0,
  total_gpu_hours: 0,
  total_memory_gb_hours: 0,
  total_storage_tb_hours: 0,
  total_upload_gb: 0,
  total_download_gb: 0,
  total_records: 0,
  avg_cpu_percent: 0,
  avg_memory_percent: 0,
  avg_gpu_percent: 0
})

const shortcuts = [
  {
    text: '今天',
    value: () => {
      const end = new Date()
      const start = new Date()
      return [start, end]
    }
  },
  {
    text: '本周',
    value: () => {
      const end = new Date()
      const start = new Date()
      start.setTime(start.getTime() - 3600 * 1000 * 24 * 7)
      return [start, end]
    }
  },
  {
    text: '本月',
    value: () => {
      const end = new Date()
      const start = new Date()
      start.setTime(start.getTime() - 3600 * 1000 * 24 * 30)
      return [start, end]
    }
  },
  {
    text: '本季度',
    value: () => {
      const end = new Date()
      const start = new Date()
      start.setTime(start.getTime() - 3600 * 1000 * 24 * 90)
      return [start, end]
    }
  }
]

const queryParams = reactive({
  page: 1,
  limit: 20,
  server_id: undefined as number | undefined,
  dateRange: [] as string[]
})

const formatDate = (dateStr: string) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return date.toLocaleDateString('zh-CN')
}

const fetchServers = async () => {
  try {
    const response = await serverApi.getServers()
    servers.value = response.data
  } catch {
    servers.value = []
  }
}

const fetchRecords = async () => {
  loading.value = true
  try {
    const params: any = {
      skip: (queryParams.page - 1) * queryParams.limit,
      limit: queryParams.limit
    }
    if (queryParams.server_id) params.server_id = queryParams.server_id
    if (queryParams.dateRange && queryParams.dateRange.length === 2) {
      params.date_from = queryParams.dateRange[0]
      params.date_to = queryParams.dateRange[1]
    }
    
    const response = await usageRecordApi.getUsageRecords(params)
    usageRecords.value = response.data
    total.value = response.data.length
  } catch {
    ElMessage.error('获取使用记录失败')
  } finally {
    loading.value = false
  }
}

const fetchStats = async () => {
  try {
    const params: any = {}
    if (statsDateRange.value && statsDateRange.value.length === 2) {
      params.date_from = statsDateRange.value[0]
      params.date_to = statsDateRange.value[1]
    }
    
    const response = await usageRecordApi.getUsageStats(params)
    Object.assign(usageStats, response.data)
  } catch {
    Object.assign(usageStats, {
      total_cpu_hours: 0,
      total_gpu_hours: 0,
      total_memory_gb_hours: 0,
      total_storage_tb_hours: 0,
      total_upload_gb: 0,
      total_download_gb: 0,
      total_records: 0,
      avg_cpu_percent: 0,
      avg_memory_percent: 0,
      avg_gpu_percent: 0
    })
  }
}

const resetQuery = () => {
  queryParams.server_id = undefined
  queryParams.dateRange = []
  queryParams.page = 1
  fetchRecords()
}

const handleView = (row: UsageRecord) => {
  selectedRecord.value = row
  detailDialogVisible.value = true
}

onMounted(() => {
  fetchServers()
  fetchRecords()
  fetchStats()
})
</script>

<style scoped>
.usage-record-container {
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
  font-size: 24px;
  color: #303133;
}

.stats-card {
  margin-bottom: 20px;
  border-radius: 12px;
  border: none;
}

.stats-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.stats-header h4 {
  margin: 0;
  font-size: 16px;
  color: #303133;
}

.stat-item {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px;
  background: #f5f7fa;
  border-radius: 8px;
}

.stat-icon {
  width: 48px;
  height: 48px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
}

.stat-icon.cpu {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.stat-icon.gpu {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
}

.stat-icon.memory {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
}

.stat-icon.storage {
  background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
}

.stat-icon.network {
  background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);
}

.stat-icon.task {
  background: linear-gradient(135deg, #a8edea 0%, #fed6e3 100%);
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 24px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 4px;
}

.stat-label {
  font-size: 13px;
  color: #909399;
}

.filter-card {
  margin-bottom: 20px;
  border-radius: 12px;
  border: none;
}

.progress-value {
  margin-left: 8px;
  font-size: 12px;
  color: #606266;
}

.pagination-container {
  display: flex;
  justify-content: center;
  padding-top: 20px;
}

.record-detail {
  padding: 10px 0;
}

.peak-item {
  padding: 16px;
  background: #f5f7fa;
  border-radius: 8px;
}

.peak-label {
  font-size: 13px;
  color: #606266;
  margin-bottom: 8px;
}

.cost-estimate {
  text-align: center;
  padding: 20px;
}

.cost-value {
  font-size: 32px;
  font-weight: 600;
  color: #67c23a;
}
</style>
