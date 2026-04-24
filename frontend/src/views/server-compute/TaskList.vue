<template>
  <div class="task-list-container">
    <div class="page-header">
      <h2 class="page-title">计算任务</h2>
      <el-button type="primary" @click="handleAdd">
        <el-icon><Plus /></el-icon>
        提交任务
      </el-button>
    </div>

    <el-card class="filter-card">
      <el-form :inline="true" :model="queryParams">
        <el-form-item label="状态">
          <el-select v-model="queryParams.status" placeholder="请选择状态" clearable>
            <el-option label="待提交" value="pending" />
            <el-option label="排队中" value="queued" />
            <el-option label="运行中" value="running" />
            <el-option label="已完成" value="completed" />
            <el-option label="失败" value="failed" />
            <el-option label="已取消" value="cancelled" />
            <el-option label="已暂停" value="paused" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="fetchTasks">
            <el-icon><Search /></el-icon>
            搜索
          </el-button>
          <el-button text @click="resetQuery">
            重置
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-tabs v-model="activeTab" class="task-tabs">
      <el-tab-pane label="全部任务" name="all">
        <el-table :data="tasks" style="width: 100%" v-loading="loading" stripe>
          <el-table-column prop="name" label="任务名称" min-width="180">
            <template #default="scope">
              <div class="task-name-cell">
                <span class="task-name">{{ scope.row.name }}</span>
                <el-tag size="small" type="info">{{ scope.row.task_id }}</el-tag>
              </div>
            </template>
          </el-table-column>
          <el-table-column prop="status" label="状态" width="100">
            <template #default="scope">
              <el-tag :type="getTaskStatusType(scope.row.status)" size="small">
                {{ getTaskStatusText(scope.row.status) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="progress" label="进度" width="150">
            <template #default="scope">
              <el-progress 
                :percentage="scope.row.progress" 
                :stroke-width="10"
                :color="getProgressColor(scope.row.progress)"
              />
            </template>
          </el-table-column>
          <el-table-column prop="server.name" label="服务器" width="120">
            <template #default="scope">
              {{ scope.row.server?.name || '-' }}
            </template>
          </el-table-column>
          <el-table-column prop="user.name" label="提交人" width="100">
            <template #default="scope">
              {{ scope.row.user?.name || '-' }}
            </template>
          </el-table-column>
          <el-table-column prop="required_cpu_cores" label="资源需求" width="150">
            <template #default="scope">
              <div class="resource-badges">
                <el-tag v-if="scope.row.required_cpu_cores > 0" size="small" type="primary">
                  CPU: {{ scope.row.required_cpu_cores }}核
                </el-tag>
                <el-tag v-if="scope.row.required_memory_gb > 0" size="small" type="success">
                  内存: {{ scope.row.required_memory_gb }}GB
                </el-tag>
                <el-tag v-if="scope.row.required_gpus > 0" size="small" type="warning">
                  GPU: {{ scope.row.required_gpus }}卡
                </el-tag>
              </div>
            </template>
          </el-table-column>
          <el-table-column prop="submit_time" label="提交时间" width="160">
            <template #default="scope">
              {{ formatDateTime(scope.row.submit_time) }}
            </template>
          </el-table-column>
          <el-table-column label="操作" width="200" fixed="right">
            <template #default="scope">
              <el-button type="primary" text @click="handleView(scope.row)">
                详情
              </el-button>
              <el-button 
                type="warning" 
                text 
                v-if="scope.row.status === 'running' && (userStore.isAdmin || userStore.isTeacher)"
                @click="handlePause(scope.row)"
              >
                暂停
              </el-button>
              <el-button 
                type="success" 
                text 
                v-if="scope.row.status === 'paused' && (userStore.isAdmin || userStore.isTeacher)"
                @click="handleResume(scope.row)"
              >
                恢复
              </el-button>
              <el-button 
                type="danger" 
                text 
                v-if="['pending', 'queued'].includes(scope.row.status)"
                @click="handleCancel(scope.row)"
              >
                取消
              </el-button>
              <el-button 
                type="danger" 
                text 
                v-if="['completed', 'failed', 'cancelled'].includes(scope.row.status)"
                @click="handleDelete(scope.row)"
              >
                删除
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-tab-pane>

      <el-tab-pane label="我的任务" name="my">
        <el-table :data="myTasks" style="width: 100%" v-loading="myLoading" stripe>
          <el-table-column prop="name" label="任务名称" min-width="180">
            <template #default="scope">
              <div class="task-name-cell">
                <span class="task-name">{{ scope.row.name }}</span>
                <el-tag size="small" type="info">{{ scope.row.task_id }}</el-tag>
              </div>
            </template>
          </el-table-column>
          <el-table-column prop="status" label="状态" width="100">
            <template #default="scope">
              <el-tag :type="getTaskStatusType(scope.row.status)" size="small">
                {{ getTaskStatusText(scope.row.status) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="progress" label="进度" width="150">
            <template #default="scope">
              <el-progress 
                :percentage="scope.row.progress" 
                :stroke-width="10"
                :color="getProgressColor(scope.row.progress)"
              />
            </template>
          </el-table-column>
          <el-table-column prop="server.name" label="服务器" width="120">
            <template #default="scope">
              {{ scope.row.server?.name || '-' }}
            </template>
          </el-table-column>
          <el-table-column prop="resource" label="资源需求" width="150">
            <template #default="scope">
              <div class="resource-badges">
                <el-tag v-if="scope.row.required_cpu_cores > 0" size="small" type="primary">
                  CPU: {{ scope.row.required_cpu_cores }}核
                </el-tag>
                <el-tag v-if="scope.row.required_memory_gb > 0" size="small" type="success">
                  内存: {{ scope.row.required_memory_gb }}GB
                </el-tag>
                <el-tag v-if="scope.row.required_gpus > 0" size="small" type="warning">
                  GPU: {{ scope.row.required_gpus }}卡
                </el-tag>
              </div>
            </template>
          </el-table-column>
          <el-table-column prop="submit_time" label="提交时间" width="160">
            <template #default="scope">
              {{ formatDateTime(scope.row.submit_time) }}
            </template>
          </el-table-column>
          <el-table-column label="操作" width="200" fixed="right">
            <template #default="scope">
              <el-button type="primary" text @click="handleView(scope.row)">
                详情
              </el-button>
              <el-button 
                type="danger" 
                text 
                v-if="['pending', 'queued'].includes(scope.row.status)"
                @click="handleCancel(scope.row)"
              >
                取消
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-tab-pane>
    </el-tabs>

    <el-dialog
      v-model="dialogVisible"
      :title="isSubmit ? '提交任务' : '任务详情'"
      width="800px"
    >
      <el-form ref="formRef" :model="form" :rules="rules" label-width="120px" v-if="isSubmit">
        <el-form-item label="任务名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入任务名称" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="form.description" type="textarea" :rows="2" placeholder="请输入任务描述" />
        </el-form-item>
        <el-divider>资源需求</el-divider>
        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="CPU核心数">
              <el-input-number v-model="form.required_cpu_cores" :min="1" :max="256" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="内存(GB)">
              <el-input-number v-model="form.required_memory_gb" :min="1" :max="1024" :precision="1" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="GPU数量">
              <el-input-number v-model="form.required_gpus" :min="0" :max="32" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="优先级">
          <el-select v-model="form.priority" style="width: 100%">
                <el-option :label="'低 (1-3)'" :value="1" />
            <el-option :label="'普通 (4-6)'" :value="5" />
            <el-option :label="'高 (7-9)'" :value="8" />
            <el-option :label="'最高 (10)'" :value="10" />
          </el-select>
        </el-form-item>
        <el-divider>执行配置</el-divider>
        <el-form-item label="工作目录">
          <el-input v-model="form.workspace_path" placeholder="如: /home/user/workspace" />
        </el-form-item>
        <el-form-item label="脚本路径">
          <el-input v-model="form.script_path" placeholder="如: /home/user/workspace/run.py" />
        </el-form-item>
        <el-form-item label="执行命令">
          <el-input v-model="form.command" type="textarea" :rows="2" placeholder="如: python run.py --lr 0.001" />
        </el-form-item>
        <el-form-item label="环境变量">
          <el-input v-model="form.environment" type="textarea" :rows="2" placeholder="如: CUDA_VISIBLE_DEVICES=0,1&#10;BATCH_SIZE=32" />
        </el-form-item>
        <el-form-item label="容器镜像">
          <el-input v-model="form.container_image" placeholder="如: pytorch/pytorch:2.0.0-cuda11.7-cudnn8-runtime" />
        </el-form-item>
        <el-form-item label="输出路径">
          <el-input v-model="form.output_path" placeholder="如: /home/user/workspace/output" />
        </el-form-item>
        <el-form-item label="日志路径">
          <el-input v-model="form.log_path" placeholder="如: /home/user/workspace/logs" />
        </el-form-item>
        <el-form-item label="预计耗时(小时)">
          <el-input-number v-model="form.estimated_duration_hours" :min="0" :max="1000" :precision="1" style="width: 200px" />
        </el-form-item>
      </el-form>

      <div v-else class="task-detail">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="任务名称">{{ selectedTask?.name }}</el-descriptions-item>
          <el-descriptions-item label="任务ID">{{ selectedTask?.task_id || '-' }}</el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :type="getTaskStatusType(selectedTask?.status || '')">
              {{ getTaskStatusText(selectedTask?.status || '') }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="进度">{{ selectedTask?.progress }}%</el-descriptions-item>
          <el-descriptions-item label="服务器">{{ selectedTask?.server?.name || '-' }}</el-descriptions-item>
          <el-descriptions-item label="提交人">{{ selectedTask?.user?.name || '-' }}</el-descriptions-item>
          <el-descriptions-item label="提交时间">{{ formatDateTime(selectedTask?.submit_time) }}</el-descriptions-item>
          <el-descriptions-item label="开始时间">{{ formatDateTime(selectedTask?.start_time) || '-' }}</el-descriptions-item>
          <el-descriptions-item label="结束时间">{{ formatDateTime(selectedTask?.end_time) || '-' }}</el-descriptions-item>
          <el-descriptions-item label="实际耗时">
            {{ selectedTask?.actual_duration_seconds ? formatDuration(selectedTask.actual_duration_seconds) : '-' }}
          </el-descriptions-item>
        </el-descriptions>

        <el-divider>资源需求</el-divider>
        <el-descriptions :column="3" border>
          <el-descriptions-item label="CPU核心数">{{ selectedTask?.required_cpu_cores }}</el-descriptions-item>
          <el-descriptions-item label="内存">{{ selectedTask?.required_memory_gb }} GB</el-descriptions-item>
          <el-descriptions-item label="GPU数量">{{ selectedTask?.required_gpus }}</el-descriptions-item>
          <el-descriptions-item label="已分配CPU">{{ selectedTask?.allocated_cpu_cores || 0 }}</el-descriptions-item>
          <el-descriptions-item label="已分配内存">{{ selectedTask?.allocated_memory_gb || 0 }} GB</el-descriptions-item>
          <el-descriptions-item label="已分配GPU">{{ selectedTask?.allocated_gpus || 0 }}</el-descriptions-item>
        </el-descriptions>

        <el-divider>执行信息</el-divider>
        <el-descriptions :column="2" border>
          <el-descriptions-item label="工作目录">{{ selectedTask?.workspace_path || '-' }}</el-descriptions-item>
          <el-descriptions-item label="脚本路径">{{ selectedTask?.script_path || '-' }}</el-descriptions-item>
          <el-descriptions-item label="执行命令">{{ selectedTask?.command || '-' }}</el-descriptions-item>
          <el-descriptions-item label="容器镜像">{{ selectedTask?.container_image || '-' }}</el-descriptions-item>
          <el-descriptions-item label="输出路径">{{ selectedTask?.output_path || '-' }}</el-descriptions-item>
          <el-descriptions-item label="日志路径">{{ selectedTask?.log_path || '-' }}</el-descriptions-item>
        </el-descriptions>

        <el-divider v-if="selectedTask?.exit_code !== null || selectedTask?.error_message || selectedTask?.result_summary">执行结果</el-divider>
        <div v-if="selectedTask?.exit_code !== null" class="result-item">
          <label>退出码:</label>
          <el-tag :type="selectedTask?.exit_code === 0 ? 'success' : 'danger'">
            {{ selectedTask?.exit_code }}
          </el-tag>
        </div>
        <div v-if="selectedTask?.error_message" class="result-item error">
          <label>错误信息:</label>
          <pre>{{ selectedTask?.error_message }}</pre>
        </div>
        <div v-if="selectedTask?.result_summary" class="result-item">
          <label>结果摘要:</label>
          <pre>{{ selectedTask?.result_summary }}</pre>
        </div>
      </div>

      <template #footer>
        <span class="dialog-footer" v-if="isSubmit">
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" :loading="submitLoading" @click="handleSubmitTask">
            提交
          </el-button>
        </span>
      </template>
    </el-dialog>

    <div class="pagination-container" v-if="tasks.length > 0">
      <el-pagination
        v-model:current-page="queryParams.page"
        v-model:page-size="queryParams.limit"
        :page-sizes="[10, 20, 50, 100]"
        :total="total"
        layout="total, sizes, prev, pager, next"
        @size-change="fetchTasks"
        @current-change="fetchTasks"
      />
    </div>

    <el-empty v-if="tasks.length === 0 && !loading" description="暂无任务数据" />
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox, type FormInstance, type FormRules } from 'element-plus'
import { Plus, Search } from '@element-plus/icons-vue'
import { useUserStore } from '../../stores'
import { computeTaskApi } from '../../api'
import type { ComputeTask } from '../../types'

const userStore = useUserStore()

const loading = ref(false)
const myLoading = ref(false)
const submitLoading = ref(false)
const dialogVisible = ref(false)
const isSubmit = ref(false)
const formRef = ref<FormInstance>()
const tasks = ref<ComputeTask[]>([])
const myTasks = ref<ComputeTask[]>([])
const total = ref(0)
const selectedTask = ref<ComputeTask | null>(null)
const activeTab = ref('all')

const queryParams = reactive({
  page: 1,
  limit: 20,
  status: ''
})

const form = reactive({
  name: '',
  description: '',
  required_cpu_cores: 1,
  required_memory_gb: 8,
  required_gpus: 0,
  priority: 5,
  workspace_path: '',
  script_path: '',
  command: '',
  environment: '',
  container_image: '',
  output_path: '',
  log_path: '',
  estimated_duration_hours: undefined
})

const rules: FormRules = {
  name: [{ required: true, message: '请输入任务名称', trigger: 'blur' }]
}

const getTaskStatusType = (status: string) => {
  const map: Record<string, string> = {
    pending: 'info',
    queued: 'warning',
    running: 'primary',
    completed: 'success',
    failed: 'danger',
    cancelled: 'info',
    paused: 'warning'
  }
  return map[status] || 'info'
}

const getTaskStatusText = (status: string) => {
  const map: Record<string, string> = {
    pending: '待提交',
    queued: '排队中',
    running: '运行中',
    completed: '已完成',
    failed: '失败',
    cancelled: '已取消',
    paused: '已暂停'
  }
  return map[status] || status
}

const getProgressColor = (percent: number) => {
  if (percent >= 90) return '#f56c6c'
  if (percent >= 70) return '#e6a23c'
  return '#67c23a'
}

const formatDateTime = (dateStr: string | undefined) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN')
}

const formatDuration = (seconds: number) => {
  const hours = Math.floor(seconds / 3600)
  const minutes = Math.floor((seconds % 3600) / 60)
  const secs = seconds % 60
  if (hours > 0) {
    return `${hours}小时${minutes}分${secs}秒`
  }
  if (minutes > 0) {
    return `${minutes}分${secs}秒`
  }
  return `${secs}秒`
}

const fetchTasks = async () => {
  loading.value = true
  try {
    const params: any = {
      skip: (queryParams.page - 1) * queryParams.limit,
      limit: queryParams.limit
    }
    if (queryParams.status) params.status = queryParams.status
    
    const response = await computeTaskApi.getTasks(params)
    tasks.value = response.data
    total.value = response.data.length
  } catch {
    ElMessage.error('获取任务列表失败')
  } finally {
    loading.value = false
  }
}

const fetchMyTasks = async () => {
  myLoading.value = true
  try {
    const response = await computeTaskApi.getMyTasks()
    myTasks.value = response.data
  } catch {
    ElMessage.error('获取我的任务列表失败')
  } finally {
    myLoading.value = false
  }
}

const resetQuery = () => {
  queryParams.status = ''
  queryParams.page = 1
  fetchTasks()
}

const resetForm = () => {
  Object.assign(form, {
    name: '',
    description: '',
    required_cpu_cores: 1,
    required_memory_gb: 8,
    required_gpus: 0,
    priority: 5,
    workspace_path: '',
    script_path: '',
    command: '',
    environment: '',
    container_image: '',
    output_path: '',
    log_path: '',
    estimated_duration_hours: undefined
  })
}

const handleAdd = () => {
  isSubmit.value = true
  selectedTask.value = null
  resetForm()
  dialogVisible.value = true
}

const handleView = (row: ComputeTask) => {
  isSubmit.value = false
  selectedTask.value = row
  dialogVisible.value = true
}

const handleCancel = (row: ComputeTask) => {
  ElMessageBox.confirm('确定要取消该任务吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await computeTaskApi.cancelTask(row.id)
      ElMessage.success('取消成功')
      fetchTasks()
      fetchMyTasks()
    } catch (error: any) {
      ElMessage.error(error.response?.data?.detail || '取消失败')
    }
  }).catch(() => {})
}

const handlePause = (row: ComputeTask) => {
  ElMessageBox.confirm('确定要暂停该任务吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await computeTaskApi.pauseTask(row.id)
      ElMessage.success('暂停成功')
      fetchTasks()
    } catch (error: any) {
      ElMessage.error(error.response?.data?.detail || '暂停失败')
    }
  }).catch(() => {})
}

const handleResume = (row: ComputeTask) => {
  ElMessageBox.confirm('确定要恢复该任务吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await computeTaskApi.resumeTask(row.id)
      ElMessage.success('恢复成功')
      fetchTasks()
    } catch (error: any) {
      ElMessage.error(error.response?.data?.detail || '恢复失败')
    }
  }).catch(() => {})
}

const handleDelete = (row: ComputeTask) => {
  ElMessageBox.confirm('确定要删除该任务吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await computeTaskApi.deleteTask(row.id)
      ElMessage.success('删除成功')
      fetchTasks()
      fetchMyTasks()
    } catch (error: any) {
      ElMessage.error(error.response?.data?.detail || '删除失败')
    }
  }).catch(() => {})
}

const handleSubmitTask = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (valid) {
      submitLoading.value = true
      try {
        await computeTaskApi.submitTask(form)
        ElMessage.success('任务提交成功')
        dialogVisible.value = false
        fetchTasks()
        fetchMyTasks()
      } catch (error: any) {
        ElMessage.error(error.response?.data?.detail || '提交失败')
      } finally {
        submitLoading.value = false
      }
    }
  })
}

onMounted(() => {
  fetchTasks()
  fetchMyTasks()
})
</script>

<style scoped>
.task-list-container {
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

.filter-card {
  margin-bottom: 20px;
  border-radius: 12px;
  border: none;
}

.task-tabs {
  background: #fff;
  border-radius: 12px;
  padding: 0 20px;
}

.task-tabs :deep(.el-tabs__header) {
  margin-bottom: 20px;
}

.task-name-cell {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.task-name {
  font-weight: 500;
  color: #303133;
}

.resource-badges {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
}

.pagination-container {
  display: flex;
  justify-content: center;
  padding-top: 20px;
}

.task-detail {
  padding: 10px 0;
}

.result-item {
  margin-bottom: 16px;
}

.result-item label {
  font-weight: 500;
  color: #606266;
  margin-right: 8px;
}

.result-item pre {
  margin: 8px 0 0 0;
  padding: 12px;
  background: #f5f7fa;
  border-radius: 4px;
  font-size: 13px;
  color: #606266;
  white-space: pre-wrap;
  word-break: break-all;
}

.result-item.error pre {
  background: #fef0f0;
  color: #f56c6c;
}
</style>
