<template>
  <div class="finance-log-container">
    <div class="page-header">
      <h2 class="page-title">操作日志</h2>
      <div class="header-actions">
        <el-button type="primary" @click="fetchData">
          <el-icon><Refresh /></el-icon>
          刷新
        </el-button>
      </div>
    </div>

    <el-row :gutter="20" class="stats-row">
      <el-col :span="6">
        <el-card class="stats-card">
          <div class="stats-content">
            <div class="stats-icon create-icon">
              <el-icon><Plus /></el-icon>
            </div>
            <div class="stats-info">
              <div class="stats-value">{{ actionStats.create }}</div>
              <div class="stats-label">新增操作</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stats-card">
          <div class="stats-content">
            <div class="stats-icon edit-icon">
              <el-icon><Edit /></el-icon>
            </div>
            <div class="stats-info">
              <div class="stats-value">{{ actionStats.update }}</div>
              <div class="stats-label">编辑操作</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stats-card">
          <div class="stats-content">
            <div class="stats-icon delete-icon">
              <el-icon><Delete /></el-icon>
            </div>
            <div class="stats-info">
              <div class="stats-value">{{ actionStats.delete }}</div>
              <div class="stats-label">删除操作</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stats-card">
          <div class="stats-content">
            <div class="stats-icon total-icon">
              <el-icon><Document /></el-icon>
            </div>
            <div class="stats-info">
              <div class="stats-value">{{ total }}</div>
              <div class="stats-label">总计</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-card class="filter-card">
      <el-form :inline="true" :model="queryParams">
        <el-form-item label="操作类型">
          <el-select v-model="queryParams.action" placeholder="全部类型" clearable>
            <el-option label="新增" value="create" />
            <el-option label="编辑" value="update" />
            <el-option label="删除" value="delete" />
          </el-select>
        </el-form-item>
        <el-form-item label="操作人角色">
          <el-select v-model="queryParams.user_role" placeholder="全部角色" clearable>
            <el-option label="管理员" value="admin" />
            <el-option label="教师" value="teacher" />
            <el-option label="学生" value="student" />
          </el-select>
        </el-form-item>
        <el-form-item label="时间范围">
          <el-date-picker
            v-model="dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            value-format="YYYY-MM-DD"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="fetchData">
            <el-icon><Search /></el-icon>
            搜索
          </el-button>
          <el-button @click="resetQuery">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card class="table-card">
      <el-table v-loading="loading" :data="logList" stripe>
        <el-table-column prop="action" label="操作类型" width="100" align="center">
          <template #default="scope">
            <el-tag :type="getActionType(scope.row.action)" size="small">
              {{ getActionText(scope.row.action) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="action_details" label="操作详情" min-width="200" show-overflow-tooltip />
        <el-table-column prop="user_name" label="操作人" width="100" />
        <el-table-column prop="user_role" label="角色" width="80" align="center">
          <template #default="scope">
            <el-tag :type="getRoleType(scope.row.user_role)" size="small">
              {{ getRoleText(scope.row.user_role) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="record_id" label="关联记录" width="100" align="center">
          <template #default="scope">
            <span v-if="scope.row.record_id" style="cursor: pointer; color: #409eff;">
              {{ scope.row.record_id }}
            </span>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column prop="ip_address" label="IP地址" width="130" />
        <el-table-column prop="created_at" label="操作时间" width="180">
          <template #default="scope">
            {{ formatDateTime(scope.row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="80" fixed="right" align="center">
          <template #default="scope">
            <el-button type="primary" link @click="handleView(scope.row)">详情</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-container">
        <el-pagination
          v-model:current-page="queryParams.page"
          v-model:page-size="queryParams.limit"
          :page-sizes="[10, 20, 50, 100]"
          :total="total"
          layout="total, sizes, prev, pager, next"
          @size-change="fetchData"
          @current-change="fetchData"
        />
      </div>
    </el-card>

    <el-dialog v-model="detailVisible" title="操作日志详情" width="600px">
      <el-descriptions :column="2" border v-if="currentLog">
        <el-descriptions-item label="操作类型">
          <el-tag :type="getActionType(currentLog.action)" size="small">
            {{ getActionText(currentLog.action) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="操作时间">
          {{ formatDateTime(currentLog.created_at) }}
        </el-descriptions-item>
        <el-descriptions-item label="操作人">{{ currentLog.user_name || '-' }}</el-descriptions-item>
        <el-descriptions-item label="操作人角色">
          <el-tag :type="getRoleType(currentLog.user_role)" size="small">
            {{ getRoleText(currentLog.user_role) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="关联记录ID">{{ currentLog.record_id || '-' }}</el-descriptions-item>
        <el-descriptions-item label="IP地址">{{ currentLog.ip_address || '-' }}</el-descriptions-item>
        <el-descriptions-item label="操作详情" :span="2">{{ currentLog.action_details || '-' }}</el-descriptions-item>
        <el-descriptions-item label="修改前" :span="2">
          <pre v-if="currentLog.old_value" class="json-display">{{ formatJson(currentLog.old_value) }}</pre>
          <span v-else>-</span>
        </el-descriptions-item>
        <el-descriptions-item label="修改后" :span="2">
          <pre v-if="currentLog.new_value" class="json-display">{{ formatJson(currentLog.new_value) }}</pre>
          <span v-else>-</span>
        </el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, watch, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import {
  Refresh, Search, Plus, Edit, Delete, Document
} from '@element-plus/icons-vue'
import { financeLogApi } from '../../api'
import type { FinanceOperationLog } from '../../types'

const loading = ref(false)
const detailVisible = ref(false)
const logList = ref<FinanceOperationLog[]>([])
const total = ref(0)
const currentLog = ref<FinanceOperationLog | null>(null)
const dateRange = ref<string[]>([])

const actionStats = computed(() => {
  const stats = { create: 0, update: 0, delete: 0 }
  logList.value.forEach(log => {
    if (log.action === 'create') stats.create++
    else if (log.action === 'update') stats.update++
    else if (log.action === 'delete') stats.delete++
  })
  return stats
})

const queryParams = reactive({
  page: 1,
  limit: 20,
  action: '',
  user_role: '',
  record_id: null as number | null,
  date_from: '',
  date_to: ''
})

watch(dateRange, (newVal) => {
  if (newVal && newVal.length === 2) {
    queryParams.date_from = newVal[0]
    queryParams.date_to = newVal[1]
  } else {
    queryParams.date_from = ''
    queryParams.date_to = ''
  }
})

const getActionType = (action?: string) => {
  const map: Record<string, string> = {
    create: 'success',
    update: 'warning',
    delete: 'danger'
  }
  return map[action || ''] || 'info'
}

const getActionText = (action?: string) => {
  const map: Record<string, string> = {
    create: '新增',
    update: '编辑',
    delete: '删除'
  }
  return map[action || ''] || action || '-'
}

const getRoleType = (role?: string) => {
  const map: Record<string, string> = {
    admin: 'danger',
    teacher: 'warning',
    student: 'primary'
  }
  return map[role || ''] || 'info'
}

const getRoleText = (role?: string) => {
  const map: Record<string, string> = {
    admin: '管理员',
    teacher: '教师',
    student: '学生'
  }
  return map[role || ''] || role || '-'
}

const formatDateTime = (dateStr?: string) => {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit'
  })
}

const formatJson = (jsonStr: string) => {
  try {
    const obj = JSON.parse(jsonStr)
    return JSON.stringify(obj, null, 2)
  } catch {
    return jsonStr
  }
}

const fetchData = async () => {
  loading.value = true
  try {
    const params: any = {
      skip: (queryParams.page - 1) * queryParams.limit,
      limit: queryParams.limit
    }
    if (queryParams.action) params.action = queryParams.action
    if (queryParams.user_role) params.user_role = queryParams.user_role
    if (queryParams.record_id) params.record_id = queryParams.record_id
    if (queryParams.date_from) params.date_from = queryParams.date_from
    if (queryParams.date_to) params.date_to = queryParams.date_to

    const response = await financeLogApi.getLogs(params)
    logList.value = response.data
    total.value = response.data.length
  } catch (error) {
    ElMessage.error('获取日志列表失败')
  } finally {
    loading.value = false
  }
}

const fetchActionStats = async () => {
  try {
    const params: any = {}
    if (queryParams.date_from) params.date_from = queryParams.date_from
    if (queryParams.date_to) params.date_to = queryParams.date_to

    await financeLogApi.getActionStats(params)
  } catch (error) {
    console.error('获取操作统计失败')
  }
}

const resetQuery = () => {
  queryParams.action = ''
  queryParams.user_role = ''
  queryParams.record_id = null
  queryParams.date_from = ''
  queryParams.date_to = ''
  queryParams.page = 1
  dateRange.value = []
  fetchData()
}

const handleView = (row: FinanceOperationLog) => {
  currentLog.value = row
  detailVisible.value = true
}

onMounted(() => {
  fetchData()
  fetchActionStats()
})
</script>

<style scoped>
.finance-log-container {
  max-width: 1600px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.page-title {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
}

.header-actions {
  display: flex;
  align-items: center;
}

.stats-row {
  margin-bottom: 20px;
}

.stats-card {
  border-radius: 12px;
  border: none;
}

.stats-content {
  display: flex;
  align-items: center;
  gap: 15px;
}

.stats-icon {
  width: 50px;
  height: 50px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
}

.create-icon {
  background: linear-gradient(135deg, #67c23a, #95d475);
  color: #fff;
}

.edit-icon {
  background: linear-gradient(135deg, #e6a23c, #f0c78a);
  color: #fff;
}

.delete-icon {
  background: linear-gradient(135deg, #f56c6c, #f89898);
  color: #fff;
}

.total-icon {
  background: linear-gradient(135deg, #409eff, #79bbff);
  color: #fff;
}

.stats-info {
  flex: 1;
}

.stats-value {
  font-size: 22px;
  font-weight: 600;
  color: #303133;
}

.stats-label {
  font-size: 13px;
  color: #909399;
  margin-top: 4px;
}

.filter-card {
  margin-bottom: 20px;
  border-radius: 12px;
  border: none;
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

.json-display {
  margin: 0;
  padding: 8px;
  background: #f5f7fa;
  border-radius: 4px;
  font-size: 12px;
  max-height: 200px;
  overflow-y: auto;
  white-space: pre-wrap;
  word-break: break-all;
}
</style>
