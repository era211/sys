<template>
  <div class="maintenance-container">
    <div class="page-header">
      <h2 class="page-title">维护管理</h2>
      <el-button type="primary" @click="handleAdd">
        <el-icon><Plus /></el-icon>
        新增维护
      </el-button>
    </div>

    <el-card class="filter-card">
      <el-form :inline="true" :model="queryParams">
        <el-form-item label="状态">
          <el-select v-model="queryParams.status" placeholder="请选择状态" clearable>
            <el-option label="计划中" value="scheduled" />
            <el-option label="进行中" value="in_progress" />
            <el-option label="已完成" value="completed" />
            <el-option label="已取消" value="cancelled" />
          </el-select>
        </el-form-item>
        <el-form-item label="类型">
          <el-select v-model="queryParams.type" placeholder="请选择类型" clearable>
            <el-option label="例行维护" value="routine" />
            <el-option label="故障维修" value="repair" />
            <el-option label="设备升级" value="upgrade" />
            <el-option label="设备检查" value="inspection" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="fetchData">
            <el-icon><Search /></el-icon>
            搜索
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card class="table-card">
      <el-table v-loading="loading" :data="maintenanceList" stripe>
        <el-table-column prop="title" label="维护标题" width="200" />
        <el-table-column prop="type" label="类型" width="120" align="center">
          <template #default="scope">
            <el-tag :type="getTypeType(scope.row.type)" size="small">
              {{ getTypeText(scope.row.type) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="device.name" label="设备名称" width="150">
          <template #default="scope">
            {{ scope.row.device?.name || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="scheduled_date" label="计划日期" width="120" />
        <el-table-column prop="completed_date" label="完成日期" width="120">
          <template #default="scope">
            {{ scope.row.completed_date || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="cost" label="费用" width="100">
          <template #default="scope">
            {{ scope.row.cost ? '¥' + scope.row.cost : '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100" align="center">
          <template #default="scope">
            <el-tag :type="getStatusType(scope.row.status)" size="small">
              {{ getStatusText(scope.row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right" align="center">
          <template #default="scope">
            <el-button type="primary" link @click="handleEdit(scope.row)">编辑</el-button>
            <el-button
              type="success"
              link
              @click="handleComplete(scope.row)"
              :disabled="scope.row.status === 'completed'"
            >
              完成
            </el-button>
            <el-button type="danger" link @click="handleDelete(scope.row)">删除</el-button>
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

    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑维护' : '新增维护'" width="600px">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
        <el-form-item label="维护标题" prop="title">
          <el-input v-model="form.title" placeholder="请输入维护标题" />
        </el-form-item>
        <el-form-item label="设备" prop="device_id">
          <el-select v-model="form.device_id" placeholder="请选择设备" style="width: 100%">
            <el-option
              v-for="device in deviceList"
              :key="device.id"
              :label="device.name"
              :value="device.id"
            />
          </el-select>
        </el-form-item>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="类型" prop="type">
              <el-select v-model="form.type" placeholder="请选择类型" style="width: 100%">
                <el-option label="例行维护" value="routine" />
                <el-option label="故障维修" value="repair" />
                <el-option label="设备升级" value="upgrade" />
                <el-option label="设备检查" value="inspection" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="状态" prop="status">
              <el-select v-model="form.status" placeholder="请选择状态" style="width: 100%">
                <el-option label="计划中" value="scheduled" />
                <el-option label="进行中" value="in_progress" />
                <el-option label="已完成" value="completed" />
                <el-option label="已取消" value="cancelled" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="计划日期" prop="scheduled_date">
              <el-date-picker
                v-model="form.scheduled_date"
                type="date"
                placeholder="请选择计划日期"
                value-format="YYYY-MM-DD"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="完成日期" prop="completed_date">
              <el-date-picker
                v-model="form.completed_date"
                type="date"
                placeholder="请选择完成日期"
                value-format="YYYY-MM-DD"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="费用" prop="cost">
          <el-input-number v-model="form.cost" :min="0" :precision="2" style="width: 100%" />
        </el-form-item>
        <el-form-item label="描述" prop="description">
          <el-input v-model="form.description" type="textarea" :rows="3" placeholder="请输入描述" />
        </el-form-item>
        <el-form-item label="备注" prop="remarks">
          <el-input v-model="form.remarks" type="textarea" :rows="2" placeholder="请输入备注" />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" :loading="submitLoading" @click="handleSubmit">确定</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox, type FormInstance, type FormRules } from 'element-plus'
import { Plus, Search } from '@element-plus/icons-vue'
import { maintenanceApi, deviceApi } from '../../api'
import type { Maintenance, Device } from '../../types'

const loading = ref(false)
const submitLoading = ref(false)
const dialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref<FormInstance>()
const maintenanceList = ref<Maintenance[]>([])
const deviceList = ref<Device[]>([])
const total = ref(0)
const editId = ref<number | null>(null)

const queryParams = reactive({
  page: 1,
  limit: 10,
  status: '',
  type: ''
})

const form = reactive({
  title: '',
  description: '',
  type: 'routine',
  status: 'scheduled',
  scheduled_date: '',
  completed_date: '',
  cost: 0,
  remarks: '',
  device_id: null as number | null
})

const rules: FormRules = {
  title: [{ required: true, message: '请输入维护标题', trigger: 'blur' }],
  device_id: [{ required: true, message: '请选择设备', trigger: 'change' }]
}

const getTypeType = (type: string) => {
  const map: Record<string, string> = {
    routine: 'info',
    repair: 'danger',
    upgrade: 'primary',
    inspection: 'warning'
  }
  return map[type] || 'info'
}

const getTypeText = (type: string) => {
  const map: Record<string, string> = {
    routine: '例行维护',
    repair: '故障维修',
    upgrade: '设备升级',
    inspection: '设备检查'
  }
  return map[type] || type
}

const getStatusType = (status: string) => {
  const map: Record<string, string> = {
    scheduled: 'info',
    in_progress: 'primary',
    completed: 'success',
    cancelled: 'danger'
  }
  return map[status] || 'info'
}

const getStatusText = (status: string) => {
  const map: Record<string, string> = {
    scheduled: '计划中',
    in_progress: '进行中',
    completed: '已完成',
    cancelled: '已取消'
  }
  return map[status] || status
}

const fetchData = async () => {
  loading.value = true
  try {
    const params: any = {
      skip: (queryParams.page - 1) * queryParams.limit,
      limit: queryParams.limit
    }
    if (queryParams.status) params.status = queryParams.status
    if (queryParams.type) params.type = queryParams.type
    
    const [mtnResponse, deviceResponse] = await Promise.all([
      maintenanceApi.getMaintenances(params),
      deviceApi.getDevices()
    ])
    
    maintenanceList.value = mtnResponse.data
    deviceList.value = deviceResponse.data
    total.value = mtnResponse.data.length
  } catch (error) {
    ElMessage.error('获取数据失败')
  } finally {
    loading.value = false
  }
}

const handleAdd = () => {
  isEdit.value = false
  editId.value = null
  Object.assign(form, {
    title: '',
    description: '',
    type: 'routine',
    status: 'scheduled',
    scheduled_date: '',
    completed_date: '',
    cost: 0,
    remarks: '',
    device_id: null
  })
  dialogVisible.value = true
}

const handleEdit = (row: Maintenance) => {
  isEdit.value = true
  editId.value = row.id
  Object.assign(form, {
    title: row.title,
    description: row.description || '',
    type: row.type,
    status: row.status,
    scheduled_date: row.scheduled_date || '',
    completed_date: row.completed_date || '',
    cost: row.cost || 0,
    remarks: row.remarks || '',
    device_id: row.device_id
  })
  dialogVisible.value = true
}

const handleSubmit = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (valid) {
      submitLoading.value = true
      try {
        const submitData: any = {
          title: form.title,
          description: form.description || undefined,
          type: form.type,
          status: form.status,
          scheduled_date: form.scheduled_date || undefined,
          completed_date: form.completed_date || undefined,
          cost: form.cost || undefined,
          remarks: form.remarks || undefined,
          device_id: form.device_id
        }
        
        if (isEdit.value && editId.value) {
          await maintenanceApi.updateMaintenance(editId.value, submitData)
          ElMessage.success('更新成功')
        } else {
          await maintenanceApi.createMaintenance(submitData)
          ElMessage.success('创建成功')
        }
        dialogVisible.value = false
        fetchData()
      } catch (error: any) {
        ElMessage.error(error.response?.data?.detail || '操作失败')
      } finally {
        submitLoading.value = false
      }
    }
  })
}

const handleComplete = (row: Maintenance) => {
  ElMessageBox.confirm('确定要标记为已完成吗？', '提示', {
    type: 'success'
  }).then(async () => {
    try {
      await maintenanceApi.updateMaintenance(row.id, { status: 'completed' })
      ElMessage.success('操作成功')
      fetchData()
    } catch (error) {
      ElMessage.error('操作失败')
    }
  }).catch(() => {})
}

const handleDelete = (row: Maintenance) => {
  ElMessageBox.confirm(`确定要删除维护记录 "${row.title}" 吗？`, '提示', {
    type: 'warning'
  }).then(async () => {
    try {
      await maintenanceApi.deleteMaintenance(row.id)
      ElMessage.success('删除成功')
      fetchData()
    } catch (error: any) {
      ElMessage.error(error.response?.data?.detail || '删除失败')
    }
  }).catch(() => {})
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.maintenance-container {
  max-width: 1400px;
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
</style>