<template>
  <div class="device-list-container">
    <div class="page-header">
      <h2 class="page-title">设备管理</h2>
      <el-button v-if="userStore.isTeacher" type="primary" @click="handleAdd">
        <el-icon><Plus /></el-icon>
        新增设备
      </el-button>
    </div>

    <el-card class="filter-card">
      <el-form :inline="true" :model="queryParams">
        <el-form-item label="设备名称">
          <el-input v-model="queryParams.keyword" placeholder="请输入设备名称" clearable style="width: 200px" />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="queryParams.status" placeholder="请选择状态" clearable>
            <el-option label="可用" value="available" />
            <el-option label="使用中" value="in_use" />
            <el-option label="维护中" value="maintenance" />
            <el-option label="不可用" value="unavailable" />
          </el-select>
        </el-form-item>
        <el-form-item label="类型">
          <el-select v-model="queryParams.type" placeholder="请选择类型" clearable>
            <el-option label="电子设备" value="electronic" />
            <el-option label="实验仪器" value="instrument" />
            <el-option label="办公设备" value="office" />
            <el-option label="其他" value="other" />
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
      <el-table v-loading="loading" :data="deviceList" stripe>
        <el-table-column prop="code" label="设备编号" width="120" />
        <el-table-column prop="name" label="设备名称" width="180" />
        <el-table-column prop="type" label="类型" width="100">
          <template #default="scope">
            <el-tag size="small">{{ getTypeText(scope.row.type) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="brand" label="品牌" width="120" />
        <el-table-column prop="model" label="型号" width="120" />
        <el-table-column prop="price" label="价格" width="120">
          <template #default="scope">
            ¥{{ scope.row.price?.toLocaleString() || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100" align="center">
          <template #default="scope">
            <el-tag :type="getStatusType(scope.row.status)" size="small">
              {{ getStatusText(scope.row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="location" label="位置" width="150" />
        <el-table-column label="操作" width="180" fixed="right" align="center">
          <template #default="scope">
            <el-button type="primary" link @click="handleView(scope.row)">详情</el-button>
            <el-button v-if="userStore.isTeacher" type="primary" link @click="handleEdit(scope.row)">编辑</el-button>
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

    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑设备' : '新增设备'" width="700px">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="设备名称" prop="name">
              <el-input v-model="form.name" placeholder="请输入设备名称" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="设备编号" prop="code">
              <el-input v-model="form.code" placeholder="请输入设备编号" :disabled="isEdit" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="类型" prop="type">
              <el-select v-model="form.type" placeholder="请选择类型" style="width: 100%">
                <el-option label="电子设备" value="electronic" />
                <el-option label="实验仪器" value="instrument" />
                <el-option label="办公设备" value="office" />
                <el-option label="其他" value="other" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="状态" prop="status">
              <el-select v-model="form.status" placeholder="请选择状态" style="width: 100%">
                <el-option label="可用" value="available" />
                <el-option label="使用中" value="in_use" />
                <el-option label="维护中" value="maintenance" />
                <el-option label="不可用" value="unavailable" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="品牌" prop="brand">
              <el-input v-model="form.brand" placeholder="请输入品牌" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="型号" prop="model">
              <el-input v-model="form.model" placeholder="请输入型号" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="序列号" prop="serial_number">
              <el-input v-model="form.serial_number" placeholder="请输入序列号" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="价格" prop="price">
              <el-input-number v-model="form.price" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="购买日期" prop="purchase_date">
              <el-date-picker
                v-model="form.purchase_date"
                type="date"
                placeholder="请选择购买日期"
                value-format="YYYY-MM-DD"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="位置" prop="location">
              <el-input v-model="form.location" placeholder="请输入位置" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="描述" prop="description">
          <el-input v-model="form.description" type="textarea" :rows="3" placeholder="请输入描述" />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" :loading="submitLoading" @click="handleSubmit">确定</el-button>
        </span>
      </template>
    </el-dialog>

    <el-dialog v-model="detailVisible" title="设备详情" width="600px">
      <el-descriptions :column="2" border>
        <el-descriptions-item label="设备编号">{{ currentDevice?.code }}</el-descriptions-item>
        <el-descriptions-item label="设备名称">{{ currentDevice?.name }}</el-descriptions-item>
        <el-descriptions-item label="类型">{{ getTypeText(currentDevice?.type) }}</el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="getStatusType(currentDevice?.status || '')">{{ getStatusText(currentDevice?.status || '') }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="品牌">{{ currentDevice?.brand || '-' }}</el-descriptions-item>
        <el-descriptions-item label="型号">{{ currentDevice?.model || '-' }}</el-descriptions-item>
        <el-descriptions-item label="价格">{{ currentDevice?.price ? '¥' + currentDevice.price.toLocaleString() : '-' }}</el-descriptions-item>
        <el-descriptions-item label="序列号">{{ currentDevice?.serial_number || '-' }}</el-descriptions-item>
        <el-descriptions-item label="购买日期">{{ currentDevice?.purchase_date || '-' }}</el-descriptions-item>
        <el-descriptions-item label="位置">{{ currentDevice?.location || '-' }}</el-descriptions-item>
        <el-descriptions-item label="描述" :span="2">{{ currentDevice?.description || '-' }}</el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, type FormInstance, type FormRules } from 'element-plus'
import { Plus, Search } from '@element-plus/icons-vue'
import { useUserStore } from '../../stores'
import { deviceApi } from '../../api'
import type { Device } from '../../types'

const userStore = useUserStore()

const loading = ref(false)
const submitLoading = ref(false)
const dialogVisible = ref(false)
const detailVisible = ref(false)
const isEdit = ref(false)
const formRef = ref<FormInstance>()
const deviceList = ref<Device[]>([])
const total = ref(0)
const editId = ref<number | null>(null)
const currentDevice = ref<Device | null>(null)

const queryParams = reactive({
  page: 1,
  limit: 10,
  keyword: '',
  status: '',
  type: ''
})

const form = reactive({
  name: '',
  code: '',
  type: '',
  brand: '',
  model: '',
  serial_number: '',
  purchase_date: '',
  price: 0,
  status: 'available',
  location: '',
  description: '',
  maintenance_cycle: 0,
  last_maintenance: '',
  laboratory_id: null as number | null,
  user_id: null as number | null
})

const rules: FormRules = {
  name: [{ required: true, message: '请输入设备名称', trigger: 'blur' }],
  code: [{ required: true, message: '请输入设备编号', trigger: 'blur' }]
}

const getStatusType = (status: string) => {
  const map: Record<string, string> = {
    available: 'success',
    in_use: 'primary',
    maintenance: 'warning',
    unavailable: 'danger'
  }
  return map[status] || 'info'
}

const getStatusText = (status: string) => {
  const map: Record<string, string> = {
    available: '可用',
    in_use: '使用中',
    maintenance: '维护中',
    unavailable: '不可用'
  }
  return map[status] || status
}

const getTypeText = (type?: string) => {
  const map: Record<string, string> = {
    electronic: '电子设备',
    instrument: '实验仪器',
    office: '办公设备',
    other: '其他'
  }
  return map[type || ''] || '-'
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
    
    const response = await deviceApi.getDevices(params)
    deviceList.value = response.data
    total.value = response.data.length
  } catch (error) {
    ElMessage.error('获取设备列表失败')
  } finally {
    loading.value = false
  }
}

const handleAdd = () => {
  isEdit.value = false
  editId.value = null
  Object.assign(form, {
    name: '',
    code: '',
    type: '',
    brand: '',
    model: '',
    serial_number: '',
    purchase_date: '',
    price: 0,
    status: 'available',
    location: '',
    description: '',
    maintenance_cycle: 0,
    last_maintenance: '',
    laboratory_id: null,
    user_id: null
  })
  dialogVisible.value = true
}

const handleEdit = (row: Device) => {
  isEdit.value = true
  editId.value = row.id
  Object.assign(form, {
    name: row.name,
    code: row.code,
    type: row.type || '',
    brand: row.brand || '',
    model: row.model || '',
    serial_number: row.serial_number || '',
    purchase_date: row.purchase_date || '',
    price: row.price || 0,
    status: row.status,
    location: row.location || '',
    description: row.description || '',
    maintenance_cycle: row.maintenance_cycle || 0,
    last_maintenance: row.last_maintenance || '',
    laboratory_id: row.laboratory_id || null,
    user_id: row.user_id || null
  })
  dialogVisible.value = true
}

const handleView = (row: Device) => {
  currentDevice.value = row
  detailVisible.value = true
}

const handleSubmit = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (valid) {
      submitLoading.value = true
      try {
        if (isEdit.value && editId.value) {
          await deviceApi.updateDevice(editId.value, form)
          ElMessage.success('更新成功')
        } else {
          await deviceApi.createDevice(form)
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

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.device-list-container {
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