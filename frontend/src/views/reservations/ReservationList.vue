<template>
  <div class="reservation-list-container">
    <div class="page-header">
      <h2 class="page-title">预约管理</h2>
      <el-button type="primary" @click="handleAdd">
        <el-icon><Plus /></el-icon>
        新增预约
      </el-button>
    </div>

    <el-card class="filter-card">
      <el-form :inline="true" :model="queryParams">
        <el-form-item label="状态">
          <el-select v-model="queryParams.status" placeholder="请选择状态" clearable>
            <el-option label="待审核" value="pending" />
            <el-option label="已通过" value="approved" />
            <el-option label="已拒绝" value="rejected" />
            <el-option label="已取消" value="cancelled" />
            <el-option label="已完成" value="completed" />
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
      <el-table v-loading="loading" :data="reservationList" stripe>
        <el-table-column prop="title" label="预约标题" width="200" />
        <el-table-column prop="purpose" label="预约目的" show-overflow-tooltip />
        <el-table-column label="预约时间" width="300">
          <template #default="scope">
            <div class="time-range">
              <el-tag type="primary" size="small">开始</el-tag>
              {{ formatDateTime(scope.row.start_time) }}
            </div>
            <div class="time-range">
              <el-tag type="success" size="small">结束</el-tag>
              {{ formatDateTime(scope.row.end_time) }}
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100" align="center">
          <template #default="scope">
            <el-tag :type="getStatusType(scope.row.status)" size="small">
              {{ getStatusText(scope.row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="user.name" label="预约人" width="100">
          <template #default="scope">
            {{ scope.row.user?.name || '-' }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="220" fixed="right" align="center">
          <template #default="scope">
            <el-button
              v-if="userStore.isTeacher && scope.row.status === 'pending'"
              type="success"
              link
              @click="handleApprove(scope.row)"
            >
              通过
            </el-button>
            <el-button
              v-if="userStore.isTeacher && scope.row.status === 'pending'"
              type="danger"
              link
              @click="handleReject(scope.row)"
            >
              拒绝
            </el-button>
            <el-button
              v-if="scope.row.status === 'pending' && scope.row.user_id === userStore.userInfo?.id"
              type="warning"
              link
              @click="handleCancel(scope.row)"
            >
              取消
            </el-button>
            <el-button type="primary" link @click="handleEdit(scope.row)">编辑</el-button>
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

    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑预约' : '新增预约'" width="600px">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
        <el-form-item label="预约标题" prop="title">
          <el-input v-model="form.title" placeholder="请输入预约标题" />
        </el-form-item>
        <el-form-item label="预约目的" prop="purpose">
          <el-input v-model="form.purpose" type="textarea" :rows="2" placeholder="请输入预约目的" />
        </el-form-item>
        <el-form-item label="开始时间" prop="start_time">
          <el-date-picker
            v-model="form.start_time"
            type="datetime"
            placeholder="请选择开始时间"
            value-format="YYYY-MM-DD HH:mm:ss"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="结束时间" prop="end_time">
          <el-date-picker
            v-model="form.end_time"
            type="datetime"
            placeholder="请选择结束时间"
            value-format="YYYY-MM-DD HH:mm:ss"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="实验室">
          <el-select v-model="form.laboratory_id" placeholder="请选择实验室（可选）" clearable style="width: 100%">
            <el-option
              v-for="lab in labList"
              :key="lab.id"
              :label="lab.name"
              :value="lab.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="设备">
          <el-select v-model="form.device_id" placeholder="请选择设备（可选）" clearable style="width: 100%">
            <el-option
              v-for="device in deviceList"
              :key="device.id"
              :label="device.name"
              :value="device.id"
            />
          </el-select>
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
import { useRoute } from 'vue-router'
import { ElMessage, ElMessageBox, type FormInstance, type FormRules } from 'element-plus'
import { Plus, Search } from '@element-plus/icons-vue'
import { useUserStore } from '../../stores'
import { reservationApi, labApi, deviceApi } from '../../api'
import type { Reservation, Laboratory, Device } from '../../types'

const route = useRoute()
const userStore = useUserStore()

const loading = ref(false)
const submitLoading = ref(false)
const dialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref<FormInstance>()
const reservationList = ref<Reservation[]>([])
const labList = ref<Laboratory[]>([])
const deviceList = ref<Device[]>([])
const total = ref(0)
const editId = ref<number | null>(null)

const queryParams = reactive({
  page: 1,
  limit: 10,
  status: ''
})

const form = reactive({
  title: '',
  purpose: '',
  start_time: '',
  end_time: '',
  laboratory_id: null as number | null,
  device_id: null as number | null,
  remarks: ''
})

const rules: FormRules = {
  title: [{ required: true, message: '请输入预约标题', trigger: 'blur' }],
  start_time: [{ required: true, message: '请选择开始时间', trigger: 'change' }],
  end_time: [{ required: true, message: '请选择结束时间', trigger: 'change' }]
}

const getStatusType = (status: string) => {
  const map: Record<string, string> = {
    pending: 'warning',
    approved: 'success',
    rejected: 'danger',
    cancelled: 'info',
    completed: 'primary'
  }
  return map[status] || 'info'
}

const getStatusText = (status: string) => {
  const map: Record<string, string> = {
    pending: '待审核',
    approved: '已通过',
    rejected: '已拒绝',
    cancelled: '已取消',
    completed: '已完成'
  }
  return map[status] || status
}

const formatDateTime = (time: string) => {
  return new Date(time).toLocaleString('zh-CN')
}

const fetchData = async () => {
  loading.value = true
  try {
    const params: any = {
      skip: (queryParams.page - 1) * queryParams.limit,
      limit: queryParams.limit
    }
    if (queryParams.status) params.status = queryParams.status
    
    const [resResponse, labResponse, deviceResponse] = await Promise.all([
      userStore.isTeacher ? reservationApi.getReservations(params) : reservationApi.getMyReservations(params),
      labApi.getLaboratories(),
      deviceApi.getDevices({ status: 'available' })
    ])
    
    reservationList.value = resResponse.data
    labList.value = labResponse.data
    deviceList.value = deviceResponse.data
    total.value = resResponse.data.length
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
    purpose: '',
    start_time: '',
    end_time: '',
    laboratory_id: null,
    device_id: null,
    remarks: ''
  })
  
  const labId = route.query.labId
  if (labId) {
    form.laboratory_id = parseInt(labId as string)
  }
  
  dialogVisible.value = true
}

const handleEdit = (row: Reservation) => {
  isEdit.value = true
  editId.value = row.id
  Object.assign(form, {
    title: row.title,
    purpose: row.purpose || '',
    start_time: row.start_time,
    end_time: row.end_time,
    laboratory_id: row.laboratory_id || null,
    device_id: row.device_id || null,
    remarks: row.remarks || ''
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
          purpose: form.purpose || undefined,
          start_time: form.start_time,
          end_time: form.end_time,
          remarks: form.remarks || undefined,
          laboratory_id: form.laboratory_id || undefined,
          device_id: form.device_id || undefined
        }
        
        if (isEdit.value && editId.value) {
          await reservationApi.updateReservation(editId.value, submitData)
          ElMessage.success('更新成功')
        } else {
          await reservationApi.createReservation(submitData)
          ElMessage.success('预约成功')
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

const handleApprove = (row: Reservation) => {
  ElMessageBox.confirm('确定要通过此预约吗？', '提示', {
    type: 'success'
  }).then(async () => {
    try {
      await reservationApi.updateReservation(row.id, { status: 'approved' })
      ElMessage.success('已通过')
      fetchData()
    } catch (error) {
      ElMessage.error('操作失败')
    }
  }).catch(() => {})
}

const handleReject = (row: Reservation) => {
  ElMessageBox.confirm('确定要拒绝此预约吗？', '提示', {
    type: 'warning'
  }).then(async () => {
    try {
      await reservationApi.updateReservation(row.id, { status: 'rejected' })
      ElMessage.success('已拒绝')
      fetchData()
    } catch (error) {
      ElMessage.error('操作失败')
    }
  }).catch(() => {})
}

const handleCancel = (row: Reservation) => {
  ElMessageBox.confirm('确定要取消此预约吗？', '提示', {
    type: 'warning'
  }).then(async () => {
    try {
      await reservationApi.updateReservation(row.id, { status: 'cancelled' })
      ElMessage.success('已取消')
      fetchData()
    } catch (error) {
      ElMessage.error('操作失败')
    }
  }).catch(() => {})
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.reservation-list-container {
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

.time-range {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 4px;
}

.time-range:last-child {
  margin-bottom: 0;
}

.pagination-container {
  display: flex;
  justify-content: flex-end;
  padding-top: 20px;
}
</style>