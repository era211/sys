<template>
  <div class="server-list-container">
    <div class="page-header">
      <h2 class="page-title">服务器管理</h2>
      <el-button v-if="userStore.isTeacher || userStore.isAdmin" type="primary" @click="handleAdd">
        <el-icon><Plus /></el-icon>
        新增服务器
      </el-button>
    </div>

    <el-card class="filter-card">
      <el-form :inline="true" :model="queryParams">
        <el-form-item label="状态">
          <el-select v-model="queryParams.status" placeholder="请选择状态" clearable>
            <el-option label="可用" value="available" />
            <el-option label="繁忙" value="busy" />
            <el-option label="维护中" value="maintenance" />
            <el-option label="离线" value="offline" />
            <el-option label="错误" value="error" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="fetchServers">
            <el-icon><Search /></el-icon>
            搜索
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-row :gutter="20">
      <el-col :xs="24" :sm="12" :md="8" v-for="server in servers" :key="server.id">
        <el-card class="server-card" shadow="hover">
          <div class="server-header">
            <div class="server-icon">
              <el-icon :size="32"><Cpu /></el-icon>
            </div>
            <el-tag :type="getStatusType(server.status)" size="small">
              {{ getStatusText(server.status) }}
            </el-tag>
          </div>
          <h3 class="server-name">{{ server.name }}</h3>
          <p class="server-code">{{ server.code }}</p>
          <div class="server-info">
            <div class="info-item" v-if="server.ip_address">
              <el-icon><Monitor /></el-icon>
              <span>{{ server.ip_address }}</span>
            </div>
            <div class="info-item" v-if="server.hostname">
              <el-icon><Connection /></el-icon>
              <span>{{ server.hostname }}</span>
            </div>
            <div class="info-item" v-if="server.location">
              <el-icon><Location /></el-icon>
              <span>{{ server.location }}</span>
            </div>
          </div>

          <div class="resource-section" v-if="server.resources">
            <el-divider />
            <div class="resource-item">
              <div class="resource-header">
                <span class="resource-name">CPU</span>
                <span class="resource-value">{{ server.resources.used_cpu_cores }} / {{ server.resources.total_cpu_cores }} 核</span>
              </div>
              <el-progress 
                :percentage="calculatePercentage(server.resources.used_cpu_cores, server.resources.total_cpu_cores)" 
                :color="getProgressColor(server.resources.cpu_usage_percent)"
              />
              <div class="resource-detail" v-if="server.resources.cpu_model">
                型号: {{ server.resources.cpu_model }} | 使用率: {{ server.resources.cpu_usage_percent }}%
              </div>
            </div>

            <div class="resource-item">
              <div class="resource-header">
                <span class="resource-name">内存</span>
                <span class="resource-value">{{ server.resources.used_memory_gb.toFixed(1) }} / {{ server.resources.total_memory_gb.toFixed(1) }} GB</span>
              </div>
              <el-progress 
                :percentage="calculatePercentage(server.resources.used_memory_gb, server.resources.total_memory_gb)" 
                :color="getProgressColor(server.resources.memory_usage_percent)"
              />
              <div class="resource-detail">
                使用率: {{ server.resources.memory_usage_percent }}%
              </div>
            </div>

            <div class="resource-item" v-if="server.resources.total_gpus > 0">
              <div class="resource-header">
                <span class="resource-name">GPU</span>
                <span class="resource-value">{{ server.resources.used_gpus }} / {{ server.resources.total_gpus }} 卡</span>
              </div>
              <el-progress 
                :percentage="calculatePercentage(server.resources.used_gpus, server.resources.total_gpus)" 
                :color="getProgressColor(server.resources.gpu_usage_percent)"
              />
              <div class="resource-detail" v-if="server.resources.gpu_model">
                型号: {{ server.resources.gpu_model }} | 显存: {{ server.resources.gpu_memory_gb }}GB | 使用率: {{ server.resources.gpu_usage_percent }}%
              </div>
            </div>

            <div class="resource-item">
              <div class="resource-header">
                <span class="resource-name">存储</span>
                <span class="resource-value">{{ server.resources.used_storage_tb.toFixed(2) }} / {{ server.resources.total_storage_tb.toFixed(2) }} TB</span>
              </div>
              <el-progress 
                :percentage="calculatePercentage(server.resources.used_storage_tb, server.resources.total_storage_tb)" 
                :color="getProgressColor(server.resources.disk_usage_percent)"
              />
            </div>

            <div class="resource-stats" v-if="server.resources.uptime_seconds > 0">
              <span>运行时间: {{ formatUptime(server.resources.uptime_seconds) }}</span>
              <span v-if="server.resources.load_average">负载: {{ server.resources.load_average }}</span>
            </div>
          </div>

          <div class="server-actions">
            <el-button type="primary" text @click="handleView(server)">
              查看详情
            </el-button>
            <el-button v-if="userStore.isTeacher || userStore.isAdmin" type="primary" text @click="handleEdit(server)">
              编辑
            </el-button>
            <el-button v-if="userStore.isTeacher || userStore.isAdmin" type="danger" text @click="handleDelete(server)">
              删除
            </el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <div class="pagination-container" v-if="servers.length > 0">
      <el-pagination
        v-model:current-page="queryParams.page"
        v-model:page-size="queryParams.limit"
        :page-sizes="[8, 16, 32]"
        :total="total"
        layout="total, sizes, prev, pager, next"
        @size-change="fetchServers"
        @current-change="fetchServers"
      />
    </div>

    <el-empty v-if="servers.length === 0 && !loading" description="暂无服务器信息" />

    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑服务器' : '新增服务器'"
      width="700px"
    >
      <el-form ref="formRef" :model="form" :rules="rules" label-width="120px">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="服务器名称" prop="name">
              <el-input v-model="form.name" placeholder="请输入服务器名称" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="服务器编号" prop="code">
              <el-input v-model="form.code" placeholder="请输入服务器编号" :disabled="isEdit" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="主机名">
              <el-input v-model="form.hostname" placeholder="请输入主机名" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="IP地址" prop="ip_address">
              <el-input v-model="form.ip_address" placeholder="请输入IP地址" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="SSH端口">
              <el-input-number v-model="form.ssh_port" :min="1" :max="65535" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="SSH用户">
              <el-input v-model="form.ssh_user" placeholder="请输入SSH用户名" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="位置">
              <el-input v-model="form.location" placeholder="请输入位置" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="机架">
              <el-input v-model="form.rack" placeholder="请输入机架编号" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="型号">
              <el-input v-model="form.model" placeholder="请输入服务器型号" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="品牌">
              <el-input v-model="form.brand" placeholder="请输入品牌" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="状态">
              <el-select v-model="form.status" placeholder="请选择状态" style="width: 100%">
                <el-option label="可用" value="available" />
                <el-option label="繁忙" value="busy" />
                <el-option label="维护中" value="maintenance" />
                <el-option label="离线" value="offline" />
                <el-option label="错误" value="error" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="是否监控">
              <el-switch v-model="form.is_monitored" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="描述">
          <el-input v-model="form.description" type="textarea" :rows="3" placeholder="请输入描述" />
        </el-form-item>

        <el-divider>资源配置</el-divider>
        
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="CPU核心数">
              <el-input-number v-model="resourceForm.total_cpu_cores" :min="0" :max="1024" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="CPU型号">
              <el-input v-model="resourceForm.cpu_model" placeholder="如: Intel Xeon Gold 6248" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="内存(GB)">
              <el-input-number v-model="resourceForm.total_memory_gb" :min="0" :max="10000" :precision="1" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="存储(TB)">
              <el-input-number v-model="resourceForm.total_storage_tb" :min="0" :max="1000" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="GPU数量">
              <el-input-number v-model="resourceForm.total_gpus" :min="0" :max="64" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="GPU型号">
              <el-input v-model="resourceForm.gpu_model" placeholder="如: NVIDIA A100" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="GPU显存(GB)">
              <el-input-number v-model="resourceForm.gpu_memory_gb" :min="0" :max="1024" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="网络带宽(Gbps)">
              <el-input-number v-model="resourceForm.network_bandwidth_gbps" :min="0" :max="400" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" :loading="submitLoading" @click="handleSubmit">确定</el-button>
        </span>
      </template>
    </el-dialog>

    <el-dialog v-model="detailDialogVisible" title="服务器详情" width="900px">
      <div v-if="selectedServer" class="server-detail">
        <el-descriptions :column="3" border>
          <el-descriptions-item label="服务器名称">{{ selectedServer.name }}</el-descriptions-item>
          <el-descriptions-item label="服务器编号">{{ selectedServer.code }}</el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :type="getStatusType(selectedServer.status)">{{ getStatusText(selectedServer.status) }}</el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="IP地址">{{ selectedServer.ip_address || '-' }}</el-descriptions-item>
          <el-descriptions-item label="主机名">{{ selectedServer.hostname || '-' }}</el-descriptions-item>
          <el-descriptions-item label="SSH端口">{{ selectedServer.ssh_port }}</el-descriptions-item>
          <el-descriptions-item label="位置">{{ selectedServer.location || '-' }}</el-descriptions-item>
          <el-descriptions-item label="机架">{{ selectedServer.rack || '-' }}</el-descriptions-item>
          <el-descriptions-item label="型号">{{ selectedServer.model || '-' }}</el-descriptions-item>
          <el-descriptions-item label="品牌">{{ selectedServer.brand || '-' }}</el-descriptions-item>
          <el-descriptions-item label="是否监控">
            <el-tag :type="selectedServer.is_monitored ? 'success' : 'info'">
              {{ selectedServer.is_monitored ? '是' : '否' }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="最后检查">
            {{ selectedServer.last_checked_at ? formatDateTime(selectedServer.last_checked_at) : '-' }}
          </el-descriptions-item>
        </el-descriptions>

        <el-divider>资源使用情况</el-divider>
        
        <div v-if="selectedServer.resources" class="resource-detail-section">
          <el-row :gutter="20">
            <el-col :span="6">
              <el-card shadow="hover">
                <div class="stat-item">
                  <div class="stat-label">CPU使用率</div>
                  <div class="stat-value">{{ selectedServer.resources.cpu_usage_percent }}%</div>
                  <el-progress 
                    :percentage="selectedServer.resources.cpu_usage_percent" 
                    :color="getProgressColor(selectedServer.resources.cpu_usage_percent)"
                  />
                </div>
              </el-card>
            </el-col>
            <el-col :span="6">
              <el-card shadow="hover">
                <div class="stat-item">
                  <div class="stat-label">内存使用率</div>
                  <div class="stat-value">{{ selectedServer.resources.memory_usage_percent }}%</div>
                  <el-progress 
                    :percentage="selectedServer.resources.memory_usage_percent" 
                    :color="getProgressColor(selectedServer.resources.memory_usage_percent)"
                  />
                </div>
              </el-card>
            </el-col>
            <el-col :span="6" v-if="selectedServer.resources.total_gpus > 0">
              <el-card shadow="hover">
                <div class="stat-item">
                  <div class="stat-label">GPU使用率</div>
                  <div class="stat-value">{{ selectedServer.resources.gpu_usage_percent }}%</div>
                  <el-progress 
                    :percentage="selectedServer.resources.gpu_usage_percent" 
                    :color="getProgressColor(selectedServer.resources.gpu_usage_percent)"
                  />
                </div>
              </el-card>
            </el-col>
            <el-col :span="6">
              <el-card shadow="hover">
                <div class="stat-item">
                  <div class="stat-label">磁盘使用率</div>
                  <div class="stat-value">{{ selectedServer.resources.disk_usage_percent }}%</div>
                  <el-progress 
                    :percentage="selectedServer.resources.disk_usage_percent" 
                    :color="getProgressColor(selectedServer.resources.disk_usage_percent)"
                  />
                </div>
              </el-card>
            </el-col>
          </el-row>

          <el-descriptions :column="3" border style="margin-top: 20px">
            <el-descriptions-item label="CPU核心">
              {{ selectedServer.resources.used_cpu_cores }} / {{ selectedServer.resources.total_cpu_cores }} 核
            </el-descriptions-item>
            <el-descriptions-item label="CPU型号">{{ selectedServer.resources.cpu_model || '-' }}</el-descriptions-item>
            <el-descriptions-item label="运行时间">{{ formatUptime(selectedServer.resources.uptime_seconds) }}</el-descriptions-item>
            <el-descriptions-item label="内存">
              {{ selectedServer.resources.used_memory_gb.toFixed(1) }} / {{ selectedServer.resources.total_memory_gb.toFixed(1) }} GB
            </el-descriptions-item>
            <el-descriptions-item label="存储">
              {{ selectedServer.resources.used_storage_tb.toFixed(2) }} / {{ selectedServer.resources.total_storage_tb.toFixed(2) }} TB
            </el-descriptions-item>
            <el-descriptions-item label="系统负载">{{ selectedServer.resources.load_average || '-' }}</el-descriptions-item>
            <el-descriptions-item label="GPU数量">
              {{ selectedServer.resources.used_gpus }} / {{ selectedServer.resources.total_gpus }} 卡
            </el-descriptions-item>
            <el-descriptions-item label="GPU型号">{{ selectedServer.resources.gpu_model || '-' }}</el-descriptions-item>
            <el-descriptions-item label="GPU显存">{{ selectedServer.resources.gpu_memory_gb }} GB</el-descriptions-item>
          </el-descriptions>
        </div>

        <el-divider>描述</el-divider>
        <p>{{ selectedServer.description || '暂无描述' }}</p>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox, type FormInstance, type FormRules } from 'element-plus'
import { Plus, Search, Cpu, Monitor, Connection, Location } from '@element-plus/icons-vue'
import { useUserStore } from '../../stores'
import { serverApi } from '../../api'
import type { Server, ServerResource } from '../../types'

const userStore = useUserStore()

const loading = ref(false)
const submitLoading = ref(false)
const dialogVisible = ref(false)
const detailDialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref<FormInstance>()
const servers = ref<Server[]>([])
const total = ref(0)
const editId = ref<number | null>(null)
const selectedServer = ref<Server | null>(null)

const queryParams = reactive({
  page: 1,
  limit: 8,
  status: ''
})

const form = reactive({
  name: '',
  code: '',
  hostname: '',
  ip_address: '',
  ssh_port: 22,
  ssh_user: '',
  location: '',
  rack: '',
  model: '',
  brand: '',
  status: 'available',
  is_monitored: true,
  description: ''
})

const resourceForm = reactive({
  total_cpu_cores: 0,
  total_memory_gb: 0,
  total_storage_tb: 0,
  total_gpus: 0,
  cpu_model: '',
  gpu_model: '',
  gpu_memory_gb: 0,
  network_bandwidth_gbps: 1
})

const rules: FormRules = {
  name: [{ required: true, message: '请输入服务器名称', trigger: 'blur' }],
  code: [{ required: true, message: '请输入服务器编号', trigger: 'blur' }],
  ip_address: [{ required: true, message: '请输入IP地址', trigger: 'blur' }]
}

const getStatusType = (status: string) => {
  const map: Record<string, string> = {
    available: 'success',
    busy: 'primary',
    maintenance: 'warning',
    offline: 'info',
    error: 'danger'
  }
  return map[status] || 'info'
}

const getStatusText = (status: string) => {
  const map: Record<string, string> = {
    available: '可用',
    busy: '繁忙',
    maintenance: '维护中',
    offline: '离线',
    error: '错误'
  }
  return map[status] || status
}

const calculatePercentage = (used: number, total: number) => {
  if (total === 0) return 0
  return Math.min(100, Math.round((used / total) * 100))
}

const getProgressColor = (percent: number) => {
  if (percent >= 90) return '#f56c6c'
  if (percent >= 70) return '#e6a23c'
  return '#67c23a'
}

const formatUptime = (seconds: number) => {
  const days = Math.floor(seconds / 86400)
  const hours = Math.floor((seconds % 86400) / 3600)
  const minutes = Math.floor((seconds % 3600) / 60)
  
  if (days > 0) {
    return `${days}天 ${hours}小时 ${minutes}分钟`
  }
  if (hours > 0) {
    return `${hours}小时 ${minutes}分钟`
  }
  return `${minutes}分钟`
}

const formatDateTime = (dateStr: string) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN')
}

const fetchServers = async () => {
  loading.value = true
  try {
    const params: any = {
      skip: (queryParams.page - 1) * queryParams.limit,
      limit: queryParams.limit
    }
    if (queryParams.status) params.status = queryParams.status
    
    const response = await serverApi.getServers(params)
    servers.value = response.data
    total.value = response.data.length
  } catch {
    ElMessage.error('获取服务器列表失败')
  } finally {
    loading.value = false
  }
}

const resetForm = () => {
  Object.assign(form, {
    name: '',
    code: '',
    hostname: '',
    ip_address: '',
    ssh_port: 22,
    ssh_user: '',
    location: '',
    rack: '',
    model: '',
    brand: '',
    status: 'available',
    is_monitored: true,
    description: ''
  })
  Object.assign(resourceForm, {
    total_cpu_cores: 0,
    total_memory_gb: 0,
    total_storage_tb: 0,
    total_gpus: 0,
    cpu_model: '',
    gpu_model: '',
    gpu_memory_gb: 0,
    network_bandwidth_gbps: 1
  })
}

const handleAdd = () => {
  isEdit.value = false
  editId.value = null
  resetForm()
  dialogVisible.value = true
}

const handleEdit = (row: Server) => {
  isEdit.value = true
  editId.value = row.id
  Object.assign(form, {
    name: row.name,
    code: row.code,
    hostname: row.hostname || '',
    ip_address: row.ip_address || '',
    ssh_port: row.ssh_port || 22,
    ssh_user: row.ssh_user || '',
    location: row.location || '',
    rack: row.rack || '',
    model: row.model || '',
    brand: row.brand || '',
    status: row.status,
    is_monitored: row.is_monitored,
    description: row.description || ''
  })
  
  if (row.resources) {
    Object.assign(resourceForm, {
      total_cpu_cores: row.resources.total_cpu_cores,
      total_memory_gb: row.resources.total_memory_gb,
      total_storage_tb: row.resources.total_storage_tb,
      total_gpus: row.resources.total_gpus,
      cpu_model: row.resources.cpu_model || '',
      gpu_model: row.resources.gpu_model || '',
      gpu_memory_gb: row.resources.gpu_memory_gb,
      network_bandwidth_gbps: row.resources.network_bandwidth_gbps
    })
  } else {
    Object.assign(resourceForm, {
      total_cpu_cores: 0,
      total_memory_gb: 0,
      total_storage_tb: 0,
      total_gpus: 0,
      cpu_model: '',
      gpu_model: '',
      gpu_memory_gb: 0,
      network_bandwidth_gbps: 1
    })
  }
  
  dialogVisible.value = true
}

const handleView = (row: Server) => {
  selectedServer.value = row
  detailDialogVisible.value = true
}

const handleDelete = (row: Server) => {
  ElMessageBox.confirm('确定要删除该服务器吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await serverApi.deleteServer(row.id)
      ElMessage.success('删除成功')
      fetchServers()
    } catch (error: any) {
      ElMessage.error(error.response?.data?.detail || '删除失败')
    }
  }).catch(() => {})
}

const handleSubmit = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (valid) {
      submitLoading.value = true
      try {
        if (isEdit.value && editId.value) {
          await serverApi.updateServer(editId.value, form)
          if (resourceForm.total_cpu_cores > 0 || resourceForm.total_memory_gb > 0 || resourceForm.total_gpus > 0) {
            await serverApi.updateServerResources(editId.value, resourceForm)
          }
          ElMessage.success('更新成功')
        } else {
          const serverResponse = await serverApi.createServer(form)
          if (resourceForm.total_cpu_cores > 0 || resourceForm.total_memory_gb > 0 || resourceForm.total_gpus > 0) {
            await serverApi.updateServerResources(serverResponse.data.id, resourceForm)
          }
          ElMessage.success('创建成功')
        }
        dialogVisible.value = false
        fetchServers()
      } catch (error: any) {
        ElMessage.error(error.response?.data?.detail || '操作失败')
      } finally {
        submitLoading.value = false
      }
    }
  })
}

onMounted(() => {
  fetchServers()
})
</script>

<style scoped>
.server-list-container {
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

.server-card {
  margin-bottom: 20px;
  border-radius: 12px;
  border: none;
  transition: all 0.3s;
}

.server-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
}

.server-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.server-icon {
  width: 56px;
  height: 56px;
  border-radius: 12px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
}

.server-name {
  margin: 0 0 4px 0;
  font-size: 18px;
  font-weight: 600;
  color: #303133;
}

.server-code {
  margin: 0 0 12px 0;
  font-size: 13px;
  color: #909399;
}

.server-info {
  display: flex;
  flex-direction: column;
  gap: 6px;
  margin-bottom: 12px;
}

.info-item {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  color: #606266;
}

.resource-section {
  margin-top: 12px;
}

.resource-item {
  margin-bottom: 16px;
}

.resource-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.resource-name {
  font-size: 14px;
  font-weight: 600;
  color: #303133;
}

.resource-value {
  font-size: 13px;
  color: #606266;
}

.resource-detail {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
}

.resource-stats {
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  color: #909399;
  padding-top: 12px;
  border-top: 1px solid #ebeef5;
}

.server-actions {
  display: flex;
  gap: 12px;
  padding-top: 12px;
  border-top: 1px solid #ebeef5;
}

.pagination-container {
  display: flex;
  justify-content: center;
  padding-top: 20px;
}

.server-detail {
  padding: 10px 0;
}

.stat-item {
  text-align: center;
}

.stat-label {
  font-size: 13px;
  color: #909399;
  margin-bottom: 8px;
}

.stat-value {
  font-size: 24px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 8px;
}

.resource-detail-section {
  margin-bottom: 20px;
}
</style>
