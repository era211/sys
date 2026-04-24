<template>
  <div class="lab-list-container">
    <div class="page-header">
      <h2 class="page-title">实验室管理</h2>
      <el-button v-if="userStore.isTeacher" type="primary" @click="handleAdd">
        <el-icon><Plus /></el-icon>
        新增实验室
      </el-button>
    </div>

    <el-card class="filter-card">
      <el-form :inline="true" :model="queryParams">
        <el-form-item label="状态">
          <el-select v-model="queryParams.status" placeholder="请选择状态" clearable>
            <el-option label="可用" value="available" />
            <el-option label="使用中" value="in_use" />
            <el-option label="维护中" value="maintenance" />
            <el-option label="不可用" value="unavailable" />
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

    <el-row :gutter="20">
      <el-col :xs="24" :sm="12" :md="8" :lg="6" v-for="lab in labList" :key="lab.id">
        <el-card class="lab-card" shadow="hover">
          <div class="lab-header">
            <div class="lab-icon">
              <el-icon :size="32"><OfficeBuilding /></el-icon>
            </div>
            <el-tag :type="getStatusType(lab.status)" size="small">
              {{ getStatusText(lab.status) }}
            </el-tag>
          </div>
          <h3 class="lab-name">{{ lab.name }}</h3>
          <div class="lab-info">
            <div class="info-item">
              <el-icon><Location /></el-icon>
              <span>{{ lab.location || '暂无' }}</span>
            </div>
            <div class="info-item">
              <el-icon><User /></el-icon>
              <span>负责人: {{ lab.manager || '暂无' }}</span>
            </div>
            <div class="info-item">
              <el-icon><UserFilled /></el-icon>
              <span>容量: {{ lab.capacity }}人</span>
            </div>
          </div>
          <p class="lab-desc" v-if="lab.description">
            {{ lab.description }}
          </p>
          <div class="lab-actions">
            <el-button type="primary" text @click="handleReserve(lab)" :disabled="lab.status !== 'available'">
              预约
            </el-button>
            <el-button v-if="userStore.isTeacher" type="primary" text @click="handleEdit(lab)">
              编辑
            </el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>
    
    <div class="pagination-container">
      <el-pagination
        v-model:current-page="queryParams.page"
        v-model:page-size="queryParams.limit"
        :page-sizes="[8, 16, 32]"
        :total="total"
        layout="total, sizes, prev, pager, next"
        @size-change="fetchData"
        @current-change="fetchData"
      />
    </div>

    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑实验室' : '新增实验室'"
      width="500px"
    >
      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
        <el-form-item label="实验室名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入实验室名称" />
        </el-form-item>
        <el-form-item label="实验室编号" prop="code">
          <el-input v-model="form.code" placeholder="请输入实验室编号" :disabled="isEdit" />
        </el-form-item>
        <el-form-item label="位置" prop="location">
          <el-input v-model="form.location" placeholder="请输入位置" />
        </el-form-item>
        <el-form-item label="容量" prop="capacity">
          <el-input-number v-model="form.capacity" :min="0" :max="1000" />
        </el-form-item>
        <el-form-item label="负责人" prop="manager">
          <el-input v-model="form.manager" placeholder="请输入负责人" />
        </el-form-item>
        <el-form-item label="状态" prop="status">
          <el-select v-model="form.status" placeholder="请选择状态" style="width: 100%">
            <el-option label="可用" value="available" />
            <el-option label="使用中" value="in_use" />
            <el-option label="维护中" value="maintenance" />
            <el-option label="不可用" value="unavailable" />
          </el-select>
        </el-form-item>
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
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox, type FormInstance, type FormRules } from 'element-plus'
import { Plus, Search, OfficeBuilding, Location, User, UserFilled } from '@element-plus/icons-vue'
import { useUserStore } from '../../stores'
import { labApi } from '../../api'
import type { Laboratory } from '../../types'

const router = useRouter()
const userStore = useUserStore()

const loading = ref(false)
const submitLoading = ref(false)
const dialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref<FormInstance>()
const labList = ref<Laboratory[]>([])
const total = ref(0)
const editId = ref<number | null>(null)

const queryParams = reactive({
  page: 1,
  limit: 8,
  status: ''
})

const form = reactive({
  name: '',
  code: '',
  location: '',
  capacity: 0,
  manager: '',
  status: 'available',
  description: ''
})

const rules: FormRules = {
  name: [{ required: true, message: '请输入实验室名称', trigger: 'blur' }],
  code: [{ required: true, message: '请输入实验室编号', trigger: 'blur' }]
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

const fetchData = async () => {
  loading.value = true
  try {
    const params: any = {
      skip: (queryParams.page - 1) * queryParams.limit,
      limit: queryParams.limit
    }
    if (queryParams.status) params.status = queryParams.status
    
    const response = await labApi.getLaboratories(params)
    labList.value = response.data
    total.value = response.data.length
  } catch (error) {
    ElMessage.error('获取实验室列表失败')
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
    location: '',
    capacity: 0,
    manager: '',
    status: 'available',
    description: ''
  })
  dialogVisible.value = true
}

const handleEdit = (row: Laboratory) => {
  isEdit.value = true
  editId.value = row.id
  Object.assign(form, {
    name: row.name,
    code: row.code,
    location: row.location || '',
    capacity: row.capacity,
    manager: row.manager || '',
    status: row.status,
    description: row.description || ''
  })
  dialogVisible.value = true
}

const handleSubmit = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (valid) {
      submitLoading.value = true
      try {
        if (isEdit.value && editId.value) {
          await labApi.updateLaboratory(editId.value, form)
          ElMessage.success('更新成功')
        } else {
          await labApi.createLaboratory(form)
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

const handleReserve = (lab: Laboratory) => {
  router.push({ path: '/reservations', query: { labId: lab.id.toString() } })
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.lab-list-container {
  max-width: 1400px;
}

.filter-card {
  margin-bottom: 20px;
  border-radius: 12px;
  border: none;
}

.lab-card {
  margin-bottom: 20px;
  border-radius: 12px;
  border: none;
  transition: all 0.3s;
}

.lab-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
}

.lab-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.lab-icon {
  width: 56px;
  height: 56px;
  border-radius: 12px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
}

.lab-name {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 12px 0;
}

.lab-info {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-bottom: 12px;
}

.info-item {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  color: #606266;
}

.lab-desc {
  font-size: 13px;
  color: #909399;
  margin: 0 0 16px 0;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

.lab-actions {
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
</style>