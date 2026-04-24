<template>
  <div class="member-list-container">
    <div class="page-header">
      <h2 class="page-title">实验室成员管理</h2>
      <el-button type="primary" @click="handleAdd">
        <el-icon><Plus /></el-icon>
        新增成员
      </el-button>
    </div>

    <el-card class="filter-card">
      <el-form :inline="true" :model="queryParams">
        <el-form-item label="姓名">
          <el-input v-model="queryParams.name" placeholder="请输入姓名" clearable />
        </el-form-item>
        <el-form-item label="学历">
          <el-select v-model="queryParams.degree" placeholder="请选择学历" clearable>
            <el-option label="博士" value="博士" />
            <el-option label="硕士" value="硕士" />
            <el-option label="本科" value="本科" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="queryParams.status" placeholder="请选择状态" clearable>
            <el-option label="在校" value="active" />
            <el-option label="毕业" value="graduated" />
            <el-option label="休学" value="leave" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">
            <el-icon><Search /></el-icon>
            搜索
          </el-button>
          <el-button @click="handleReset">
            <el-icon><Refresh /></el-icon>
            重置
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card class="table-card">
      <el-table
        v-loading="loading"
        :data="memberList"
        stripe
        style="width: 100%"
      >
        <el-table-column prop="id" label="ID" width="80" align="center" />
        <el-table-column prop="avatar_url" label="照片" width="80" align="center">
          <template #default="scope">
            <el-avatar :size="40" class="table-avatar">
              <template v-if="scope.row.avatar_url">
                <img :src="scope.row.avatar_url" :alt="scope.row.name" />
              </template>
              <template v-else>
                {{ scope.row.name.charAt(0) }}
              </template>
            </el-avatar>
          </template>
        </el-table-column>
        <el-table-column prop="name" label="姓名" width="100" />
        <el-table-column prop="student_id" label="学号" width="130" />
        <el-table-column prop="degree" label="学历" width="80" align="center">
          <template #default="scope">
            <el-tag :type="getDegreeType(scope.row.degree)" size="small">
              {{ scope.row.degree }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="grade" label="年级" width="100" align="center" />
        <el-table-column prop="major" label="专业" width="150" />
        <el-table-column prop="advisor" label="导师" width="120" />
        <el-table-column prop="research_topic" label="研究课题" min-width="200" show-overflow-tooltip />
        <el-table-column prop="email" label="邮箱" width="180" />
        <el-table-column prop="status" label="状态" width="80" align="center">
          <template #default="scope">
            <el-tag :type="getStatusType(scope.row.status)" size="small">
              {{ getStatusText(scope.row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="enrollment_date" label="入学日期" width="120" align="center" />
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
      :title="isEdit ? '编辑成员' : '新增成员'"
      width="700px"
      :close-on-click-modal="false"
    >
      <el-scrollbar max-height="550px">
        <el-form
          ref="formRef"
          :model="form"
          :rules="rules"
          label-width="100px"
        >
          <el-row :gutter="20">
            <el-col :span="24">
              <el-form-item label="照片">
                <el-upload
                  class="avatar-uploader"
                  :action="uploadUrl"
                  :headers="uploadHeaders"
                  :show-file-list="false"
                  :on-success="handleAvatarSuccess"
                  :on-error="handleAvatarError"
                  :before-upload="beforeAvatarUpload"
                  accept="image/*"
                >
                  <el-avatar v-if="form.avatar_url" :size="80" class="avatar-preview">
                    <img :src="form.avatar_url" :alt="form.name" />
                  </el-avatar>
                  <el-icon v-else class="avatar-uploader-icon"><Plus /></el-icon>
                </el-upload>
                <div class="upload-tip">点击上传照片（支持 jpg、png 格式，大小不超过 2MB）</div>
              </el-form-item>
            </el-col>
          </el-row>
          
          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="姓名" prop="name">
                <el-input v-model="form.name" placeholder="请输入姓名" />
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="学号" prop="student_id">
                <el-input v-model="form.student_id" placeholder="请输入学号" />
              </el-form-item>
            </el-col>
          </el-row>
          
          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="学历" prop="degree">
                <el-select v-model="form.degree" placeholder="请选择学历" style="width: 100%">
                  <el-option label="博士" value="博士" />
                  <el-option label="硕士" value="硕士" />
                  <el-option label="本科" value="本科" />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="年级" prop="grade">
                <el-input v-model="form.grade" placeholder="如：2023级" />
              </el-form-item>
            </el-col>
          </el-row>
          
          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="专业" prop="major">
                <el-input v-model="form.major" placeholder="请输入专业" />
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="导师" prop="advisor">
                <el-select
                  v-model="form.advisor_id"
                  placeholder="请选择导师"
                  style="width: 100%"
                  filterable
                  @change="handleAdvisorChange"
                  clearable
                >
                  <el-option
                    v-for="teacher in teacherList"
                    :key="teacher.id"
                    :label="teacher.name"
                    :value="teacher.id"
                  />
                </el-select>
              </el-form-item>
            </el-col>
          </el-row>
          
          <el-form-item label="研究课题" prop="research_topic">
            <el-input v-model="form.research_topic" placeholder="请输入研究课题" />
          </el-form-item>
          
          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="邮箱" prop="email">
                <el-input v-model="form.email" placeholder="请输入邮箱" />
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="电话" prop="phone">
                <el-input v-model="form.phone" placeholder="请输入电话" />
              </el-form-item>
            </el-col>
          </el-row>
          
          <el-form-item label="个人简介" prop="bio">
            <el-input
              v-model="form.bio"
              type="textarea"
              :rows="4"
              placeholder="请输入个人简介"
            />
          </el-form-item>
          
          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="入学日期" prop="enrollment_date">
                <el-date-picker
                  v-model="form.enrollment_date"
                  type="date"
                  placeholder="选择入学日期"
                  value-format="YYYY-MM-DD"
                  style="width: 100%"
                />
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="毕业日期" prop="graduation_date">
                <el-date-picker
                  v-model="form.graduation_date"
                  type="date"
                  placeholder="选择毕业日期"
                  value-format="YYYY-MM-DD"
                  style="width: 100%"
                />
              </el-form-item>
            </el-col>
          </el-row>
          
          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="状态" prop="status">
                <el-select v-model="form.status" placeholder="请选择状态" style="width: 100%">
                  <el-option label="在校" value="active" />
                  <el-option label="毕业" value="graduated" />
                  <el-option label="休学" value="leave" />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="排序" prop="sort_order">
                <el-input-number v-model="form.sort_order" :min="0" :max="999" />
              </el-form-item>
            </el-col>
          </el-row>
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
      title="成员详情"
      width="600px"
    >
      <div v-if="selectedMember" class="member-detail">
        <div class="detail-header">
          <el-avatar :size="80" class="detail-avatar">
            <template v-if="selectedMember.avatar_url">
              <img :src="selectedMember.avatar_url" :alt="selectedMember.name" />
            </template>
            <template v-else>
              {{ selectedMember.name.charAt(0) }}
            </template>
          </el-avatar>
          <div class="detail-header-info">
            <h3>{{ selectedMember.name }}</h3>
            <el-tag :type="getDegreeType(selectedMember.degree)" size="small" v-if="selectedMember.degree">
              {{ selectedMember.degree }}
            </el-tag>
            <el-tag :type="getStatusType(selectedMember.status)" size="small" style="margin-left: 8px">
              {{ getStatusText(selectedMember.status) }}
            </el-tag>
          </div>
        </div>
        
        <el-descriptions :column="2" border>
          <el-descriptions-item label="学号">{{ selectedMember.student_id || '-' }}</el-descriptions-item>
          <el-descriptions-item label="年级">{{ selectedMember.grade || '-' }}</el-descriptions-item>
          <el-descriptions-item label="专业">{{ selectedMember.major || '-' }}</el-descriptions-item>
          <el-descriptions-item label="导师">{{ selectedMember.advisor || '-' }}</el-descriptions-item>
          <el-descriptions-item label="研究课题" :span="2">{{ selectedMember.research_topic || '-' }}</el-descriptions-item>
          <el-descriptions-item label="邮箱">{{ selectedMember.email || '-' }}</el-descriptions-item>
          <el-descriptions-item label="电话">{{ selectedMember.phone || '-' }}</el-descriptions-item>
          <el-descriptions-item label="入学日期">{{ selectedMember.enrollment_date || '-' }}</el-descriptions-item>
          <el-descriptions-item label="毕业日期">{{ selectedMember.graduation_date || '-' }}</el-descriptions-item>
        </el-descriptions>
        
        <el-divider content-position="left" v-if="selectedMember.bio">个人简介</el-divider>
        <div v-if="selectedMember.bio" class="detail-content">
          {{ selectedMember.bio }}
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox, type FormInstance, type FormRules, UploadFile, UploadProps } from 'element-plus'
import { Plus, Search, Refresh } from '@element-plus/icons-vue'
import { labMemberApi, teacherApi } from '../../api'
import type { LabMember, Teacher } from '../../types'

const loading = ref(false)
const submitLoading = ref(false)
const dialogVisible = ref(false)
const viewDialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref<FormInstance>()
const memberList = ref<LabMember[]>([])
const teacherList = ref<Teacher[]>([])
const total = ref(0)
const editId = ref<number | null>(null)
const selectedMember = ref<LabMember | null>(null)

const uploadUrl = '/api/upload/'

const uploadHeaders = computed(() => {
  const token = localStorage.getItem('token')
  return token ? { Authorization: `Bearer ${token}` } : {}
})

const queryParams = reactive({
  page: 1,
  limit: 10,
  name: '',
  degree: '',
  status: ''
})

const form = reactive({
  name: '',
  student_id: '',
  avatar_url: '',
  degree: '硕士',
  grade: '',
  major: '',
  advisor: '',
  advisor_id: null as number | null,
  research_topic: '',
  email: '',
  phone: '',
  bio: '',
  enrollment_date: '',
  graduation_date: '',
  status: 'active',
  sort_order: 0
})

const rules: FormRules = {
  name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  student_id: [{ required: true, message: '请输入学号', trigger: 'blur' }],
  degree: [{ required: true, message: '请选择学历', trigger: 'change' }]
}

const getDegreeType = (degree: string | undefined) => {
  if (!degree) return 'info'
  const map: Record<string, string> = {
    '博士': 'danger',
    '硕士': 'primary',
    '本科': 'warning'
  }
  return map[degree] || 'info'
}

const getStatusType = (status: string) => {
  const map: Record<string, string> = {
    active: 'success',
    graduated: 'info',
    leave: 'warning'
  }
  return map[status] || 'info'
}

const getStatusText = (status: string) => {
  const map: Record<string, string> = {
    active: '在校',
    graduated: '毕业',
    leave: '休学'
  }
  return map[status] || status
}

const handleAvatarSuccess: UploadProps['onSuccess'] = (response: any) => {
  if (response && response.url) {
    form.avatar_url = response.url
    ElMessage.success('照片上传成功')
  } else {
    ElMessage.error('上传失败，请重试')
  }
}

const handleAvatarError: UploadProps['onError'] = (error: any) => {
  console.error('照片上传失败:', error)
  ElMessage.error('上传失败，请检查网络连接或重试')
}

const beforeAvatarUpload: UploadProps['beforeUpload'] = (rawFile: File) => {
  const isImage = rawFile.type.startsWith('image/')
  const isLt2M = rawFile.size / 1024 / 1024 < 2

  if (!isImage) {
    ElMessage.error('只能上传图片文件！')
    return false
  }
  if (!isLt2M) {
    ElMessage.error('图片大小不能超过 2MB！')
    return false
  }
  return true
}

const handleAdvisorChange = (val: number | null) => {
  if (val) {
    const teacher = teacherList.value.find(t => t.id === val)
    if (teacher) {
      form.advisor = teacher.name
    }
  } else {
    form.advisor = ''
  }
}

const fetchData = async () => {
  loading.value = true
  try {
    const params: any = {
      skip: (queryParams.page - 1) * queryParams.limit,
      limit: queryParams.limit
    }
    if (queryParams.degree) params.degree = queryParams.degree
    if (queryParams.status) params.status = queryParams.status
    
    const response = await labMemberApi.getLabMembers(params)
    memberList.value = response.data || []
    total.value = response.data ? response.data.length : 0
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '获取实验室成员列表失败')
    memberList.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

const fetchTeachers = async () => {
  try {
    const response = await teacherApi.getTeachers({ is_active: true })
    teacherList.value = response.data || []
  } catch (error: any) {
    console.error('获取教师列表失败:', error)
    teacherList.value = []
  }
}

const handleSearch = () => {
  queryParams.page = 1
  fetchData()
}

const handleReset = () => {
  queryParams.name = ''
  queryParams.degree = ''
  queryParams.status = ''
  handleSearch()
}

const resetForm = () => {
  Object.assign(form, {
    name: '',
    student_id: '',
    avatar_url: '',
    degree: '硕士',
    grade: '',
    major: '',
    advisor: '',
    advisor_id: null,
    research_topic: '',
    email: '',
    phone: '',
    bio: '',
    enrollment_date: '',
    graduation_date: '',
    status: 'active',
    sort_order: 0
  })
}

const handleAdd = () => {
  isEdit.value = false
  editId.value = null
  resetForm()
  fetchTeachers()
  dialogVisible.value = true
}

const handleView = (row: LabMember) => {
  selectedMember.value = row
  viewDialogVisible.value = true
}

const handleEdit = (row: LabMember) => {
  isEdit.value = true
  editId.value = row.id
  fetchTeachers()
  
  Object.assign(form, {
    name: row.name,
    student_id: row.student_id || '',
    avatar_url: row.avatar_url || '',
    degree: row.degree || '硕士',
    grade: row.grade || '',
    major: row.major || '',
    advisor: row.advisor || '',
    advisor_id: row.advisor_id || null,
    research_topic: row.research_topic || '',
    email: row.email || '',
    phone: row.phone || '',
    bio: row.bio || '',
    enrollment_date: row.enrollment_date || '',
    graduation_date: row.graduation_date || '',
    status: row.status || 'active',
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
          student_id: form.student_id,
          avatar_url: form.avatar_url || undefined,
          degree: form.degree,
          grade: form.grade || undefined,
          major: form.major || undefined,
          advisor: form.advisor || undefined,
          advisor_id: form.advisor_id || undefined,
          research_topic: form.research_topic || undefined,
          bio: form.bio || undefined,
          email: form.email || undefined,
          phone: form.phone || undefined,
          enrollment_date: form.enrollment_date || undefined,
          graduation_date: form.graduation_date || undefined,
          status: form.status,
          sort_order: form.sort_order
        }
        
        if (isEdit.value && editId.value) {
          await labMemberApi.updateLabMember(editId.value, submitData)
          ElMessage.success('更新成功')
        } else {
          await labMemberApi.createLabMember(submitData)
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

const handleDelete = (row: LabMember) => {
  ElMessageBox.confirm(`确定要删除成员 "${row.name}" 吗？`, '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await labMemberApi.deleteLabMember(row.id)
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
.member-list-container {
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

.member-detail {
  line-height: 1.8;
}

.detail-content {
  color: #606266;
  font-size: 14px;
  white-space: pre-wrap;
}

.table-avatar {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.avatar-uploader {
  text-align: center;
}

.avatar-uploader :deep(.el-upload) {
  border: 1px dashed #d9d9d9;
  border-radius: 8px;
  cursor: pointer;
  position: relative;
  overflow: hidden;
  transition: var(--el-transition-duration-fast);
}

.avatar-uploader :deep(.el-upload:hover) {
  border-color: #409eff;
}

.avatar-uploader-icon {
  font-size: 28px;
  color: #8c939d;
  width: 80px;
  height: 80px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.avatar-preview {
  width: 80px;
  height: 80px;
  display: block;
}

.upload-tip {
  font-size: 12px;
  color: #909399;
  margin-top: 8px;
}

.detail-header {
  display: flex;
  align-items: center;
  gap: 20px;
  margin-bottom: 20px;
  padding-bottom: 20px;
  border-bottom: 1px solid #ebeef5;
}

.detail-avatar {
  width: 80px;
  height: 80px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  font-size: 32px;
}

.detail-header-info h3 {
  margin: 0 0 12px 0;
  font-size: 20px;
  color: #303133;
}
</style>
