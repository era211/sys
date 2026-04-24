<template>
  <div class="lab-profile-container">
    <div class="page-header">
      <h2 class="page-title">实验室概况管理</h2>
      <el-button type="primary" @click="handleAdd">
        <el-icon><Plus /></el-icon>
        新增实验室
      </el-button>
    </div>

    <el-card class="table-card">
      <el-table
        v-loading="loading"
        :data="profileList"
        stripe
        style="width: 100%"
      >
        <el-table-column prop="id" label="ID" width="80" align="center" />
        <el-table-column prop="name" label="实验室名称" min-width="200" />
        <el-table-column prop="name_en" label="英文名" min-width="200" />
        <el-table-column prop="code" label="编号" width="120" />
        <el-table-column prop="director" label="主任" width="100" />
        <el-table-column prop="established_year" label="成立年份" width="100" align="center" />
        <el-table-column prop="location" label="位置" width="150" />
        <el-table-column prop="is_active" label="状态" width="80" align="center">
          <template #default="scope">
            <el-tag :type="scope.row.is_active ? 'success' : 'danger'" size="small">
              {{ scope.row.is_active ? '启用' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="sort_order" label="排序" width="80" align="center" />
        <el-table-column label="操作" width="200" fixed="right" align="center">
          <template #default="scope">
            <el-button type="primary" link @click="handleView(scope.row)">查看</el-button>
            <el-button type="primary" link @click="handleEdit(scope.row)">编辑</el-button>
            <el-button type="danger" link @click="handleDelete(scope.row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <div class="pagination-container">
        <el-pagination
          v-model:current-page="queryParams.page"
          v-model:page-size="queryParams.limit"
          :page-sizes="[10, 20, 50, 100]"
          :total="total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="fetchData"
          @current-change="fetchData"
        />
      </div>
    </el-card>

    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑实验室概况' : '新增实验室概况'"
      width="900px"
      :close-on-click-modal="false"
    >
      <el-scrollbar max-height="500px">
        <el-form
          ref="formRef"
          :model="form"
          :rules="rules"
          label-width="120px"
        >
          <el-divider>基本信息</el-divider>
          
          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="实验室名称" prop="name">
                <el-input v-model="form.name" placeholder="请输入实验室名称" />
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="英文名" prop="name_en">
                <el-input v-model="form.name_en" placeholder="请输入英文名" />
              </el-form-item>
            </el-col>
          </el-row>
          
          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="编号" prop="code">
                <el-input v-model="form.code" placeholder="请输入实验室编号" />
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="成立年份" prop="established_year">
                <el-input-number v-model="form.established_year" :min="1900" :max="2100" style="width: 100%" />
              </el-form-item>
            </el-col>
          </el-row>
          
          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="主任" prop="director">
                <el-input v-model="form.director" placeholder="请输入实验室主任" />
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="主任职称" prop="director_title">
                <el-input v-model="form.director_title" placeholder="请输入主任职称" />
              </el-form-item>
            </el-col>
          </el-row>
          
          <el-row :gutter="20">
            <el-col :span="8">
              <el-form-item label="位置" prop="location">
                <el-input v-model="form.location" placeholder="请输入位置" />
              </el-form-item>
            </el-col>
            <el-col :span="8">
              <el-form-item label="建筑" prop="building">
                <el-input v-model="form.building" placeholder="请输入建筑" />
              </el-form-item>
            </el-col>
            <el-col :span="8">
              <el-form-item label="房间" prop="room">
                <el-input v-model="form.room" placeholder="请输入房间号" />
              </el-form-item>
            </el-col>
          </el-row>
          
          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="联系邮箱" prop="contact_email">
                <el-input v-model="form.contact_email" placeholder="请输入联系邮箱" />
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="联系电话" prop="contact_phone">
                <el-input v-model="form.contact_phone" placeholder="请输入联系电话" />
              </el-form-item>
            </el-col>
          </el-row>
          
          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="状态" prop="is_active">
                <el-radio-group v-model="form.is_active">
                  <el-radio :value="true">启用</el-radio>
                  <el-radio :value="false">禁用</el-radio>
                </el-radio-group>
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="排序" prop="sort_order">
                <el-input-number v-model="form.sort_order" :min="0" :max="999" />
              </el-form-item>
            </el-col>
          </el-row>
          
          <el-divider>详细介绍</el-divider>
          
          <el-form-item label="简介" prop="introduction">
            <el-input
              v-model="form.introduction"
              type="textarea"
              :rows="4"
              placeholder="请输入实验室简介"
            />
          </el-form-item>
          
          <el-form-item label="使命" prop="mission">
            <el-input
              v-model="form.mission"
              type="textarea"
              :rows="3"
              placeholder="请输入实验室使命"
            />
          </el-form-item>
          
          <el-form-item label="愿景" prop="vision">
            <el-input
              v-model="form.vision"
              type="textarea"
              :rows="3"
              placeholder="请输入实验室愿景"
            />
          </el-form-item>
          
          <el-form-item label="发展历程" prop="history">
            <el-input
              v-model="form.history"
              type="textarea"
              :rows="4"
              placeholder="请输入发展历程"
            />
          </el-form-item>
          
          <el-form-item label="实验设施" prop="facilities">
            <el-input
              v-model="form.facilities"
              type="textarea"
              :rows="4"
              placeholder="请输入实验设施"
            />
          </el-form-item>
          
          <el-form-item label="成果概览" prop="achievements_overview">
            <el-input
              v-model="form.achievements_overview"
              type="textarea"
              :rows="3"
              placeholder="请输入成果概览"
            />
          </el-form-item>
        </el-form>
      </el-scrollbar>
      
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" :loading="submitLoading" @click="handleSubmit">
            确定
          </el-button>
        </span>
      </template>
    </el-dialog>

    <el-dialog
      v-model="viewDialogVisible"
      title="实验室概况详情"
      width="800px"
    >
      <div v-if="selectedProfile" class="profile-detail">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="实验室名称" :span="2">{{ selectedProfile.name }}</el-descriptions-item>
          <el-descriptions-item label="英文名" :span="2">{{ selectedProfile.name_en || '-' }}</el-descriptions-item>
          <el-descriptions-item label="编号">{{ selectedProfile.code || '-' }}</el-descriptions-item>
          <el-descriptions-item label="成立年份">{{ selectedProfile.established_year || '-' }}</el-descriptions-item>
          <el-descriptions-item label="主任">{{ selectedProfile.director || '-' }}</el-descriptions-item>
          <el-descriptions-item label="主任职称">{{ selectedProfile.director_title || '-' }}</el-descriptions-item>
          <el-descriptions-item label="位置">{{ selectedProfile.location || '-' }}</el-descriptions-item>
          <el-descriptions-item label="建筑/房间">
            {{ selectedProfile.building || '-' }}
            <span v-if="selectedProfile.room">{{ selectedProfile.room }}</span>
          </el-descriptions-item>
          <el-descriptions-item label="联系邮箱">{{ selectedProfile.contact_email || '-' }}</el-descriptions-item>
          <el-descriptions-item label="联系电话">{{ selectedProfile.contact_phone || '-' }}</el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :type="selectedProfile.is_active ? 'success' : 'danger'" size="small">
              {{ selectedProfile.is_active ? '启用' : '禁用' }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="排序">{{ selectedProfile.sort_order }}</el-descriptions-item>
        </el-descriptions>
        
        <el-divider content-position="left" v-if="selectedProfile.introduction">简介</el-divider>
        <div v-if="selectedProfile.introduction" class="detail-content">
          {{ selectedProfile.introduction }}
        </div>
        
        <el-divider content-position="left" v-if="selectedProfile.mission">使命</el-divider>
        <div v-if="selectedProfile.mission" class="detail-content">
          {{ selectedProfile.mission }}
        </div>
        
        <el-divider content-position="left" v-if="selectedProfile.vision">愿景</el-divider>
        <div v-if="selectedProfile.vision" class="detail-content">
          {{ selectedProfile.vision }}
        </div>
        
        <el-divider content-position="left" v-if="selectedProfile.history">发展历程</el-divider>
        <div v-if="selectedProfile.history" class="detail-content">
          {{ selectedProfile.history }}
        </div>
        
        <el-divider content-position="left" v-if="selectedProfile.facilities">实验设施</el-divider>
        <div v-if="selectedProfile.facilities" class="detail-content">
          {{ selectedProfile.facilities }}
        </div>
        
        <el-divider content-position="left" v-if="selectedProfile.achievements_overview">成果概览</el-divider>
        <div v-if="selectedProfile.achievements_overview" class="detail-content">
          {{ selectedProfile.achievements_overview }}
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox, type FormInstance, type FormRules } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import { labProfileApi } from '../../api'
import type { LabProfile } from '../../types'

const loading = ref(false)
const submitLoading = ref(false)
const dialogVisible = ref(false)
const viewDialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref<FormInstance>()
const profileList = ref<LabProfile[]>([])
const total = ref(0)
const editId = ref<number | null>(null)
const selectedProfile = ref<LabProfile | null>(null)

const queryParams = reactive({
  page: 1,
  limit: 10
})

const form = reactive({
  name: '',
  name_en: '',
  code: '',
  location: '',
  building: '',
  room: '',
  established_year: 2020,
  director: '',
  director_title: '',
  contact_email: '',
  contact_phone: '',
  introduction: '',
  mission: '',
  vision: '',
  history: '',
  facilities: '',
  achievements_overview: '',
  is_active: true,
  sort_order: 0
})

const rules: FormRules = {
  name: [{ required: true, message: '请输入实验室名称', trigger: 'blur' }]
}

const fetchData = async () => {
  loading.value = true
  try {
    const params: any = {
      skip: (queryParams.page - 1) * queryParams.limit,
      limit: queryParams.limit
    }
    
    const response = await labProfileApi.getLabProfiles(params)
    profileList.value = response.data
    total.value = response.data.length
  } catch {
    ElMessage.error('获取实验室概况列表失败')
    profileList.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

const resetForm = () => {
  Object.assign(form, {
    name: '',
    name_en: '',
    code: '',
    location: '',
    building: '',
    room: '',
    established_year: 2020,
    director: '',
    director_title: '',
    contact_email: '',
    contact_phone: '',
    introduction: '',
    mission: '',
    vision: '',
    history: '',
    facilities: '',
    achievements_overview: '',
    is_active: true,
    sort_order: 0
  })
}

const handleAdd = () => {
  isEdit.value = false
  editId.value = null
  resetForm()
  dialogVisible.value = true
}

const handleView = (row: LabProfile) => {
  selectedProfile.value = row
  viewDialogVisible.value = true
}

const handleEdit = (row: LabProfile) => {
  isEdit.value = true
  editId.value = row.id
  Object.assign(form, {
    name: row.name,
    name_en: row.name_en || '',
    code: row.code || '',
    location: row.location || '',
    building: row.building || '',
    room: row.room || '',
    established_year: row.established_year || 2020,
    director: row.director || '',
    director_title: row.director_title || '',
    contact_email: row.contact_email || '',
    contact_phone: row.contact_phone || '',
    introduction: row.introduction || '',
    mission: row.mission || '',
    vision: row.vision || '',
    history: row.history || '',
    facilities: row.facilities || '',
    achievements_overview: row.achievements_overview || '',
    is_active: row.is_active !== false,
    sort_order: row.sort_order || 0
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
          name: form.name,
          name_en: form.name_en || undefined,
          code: form.code || undefined,
          location: form.location || undefined,
          building: form.building || undefined,
          room: form.room || undefined,
          established_year: form.established_year || undefined,
          director: form.director || undefined,
          director_title: form.director_title || undefined,
          contact_email: form.contact_email || undefined,
          contact_phone: form.contact_phone || undefined,
          introduction: form.introduction || undefined,
          mission: form.mission || undefined,
          vision: form.vision || undefined,
          history: form.history || undefined,
          facilities: form.facilities || undefined,
          achievements_overview: form.achievements_overview || undefined,
          is_active: form.is_active,
          sort_order: form.sort_order
        }
        
        if (isEdit.value && editId.value) {
          await labProfileApi.updateLabProfile(editId.value, submitData)
          ElMessage.success('更新成功')
        } else {
          await labProfileApi.createLabProfile(submitData)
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

const handleDelete = (row: LabProfile) => {
  ElMessageBox.confirm(`确定要删除实验室概况 "${row.name}" 吗？`, '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await labProfileApi.deleteLabProfile(row.id)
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
.lab-profile-container {
  max-width: 1400px;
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

.profile-detail {
  line-height: 1.8;
}

.detail-content {
  color: #606266;
  font-size: 14px;
  white-space: pre-wrap;
}
</style>
