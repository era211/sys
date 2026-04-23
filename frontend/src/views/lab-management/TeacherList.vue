<template>
  <div class="teacher-list-container">
    <div class="page-header">
      <h2 class="page-title">教师信息管理</h2>
      <el-button type="primary" @click="handleAdd">
        <el-icon><Plus /></el-icon>
        新增教师
      </el-button>
    </div>

    <el-card class="filter-card">
      <el-form :inline="true" :model="queryParams">
        <el-form-item label="姓名">
          <el-input v-model="queryParams.name" placeholder="请输入姓名" clearable />
        </el-form-item>
        <el-form-item label="职称">
          <el-select v-model="queryParams.title" placeholder="请选择职称" clearable>
            <el-option label="教授" value="教授" />
            <el-option label="副教授" value="副教授" />
            <el-option label="讲师" value="讲师" />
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
        :data="teacherList"
        stripe
        style="width: 100%"
      >
        <el-table-column prop="id" label="ID" width="80" align="center" />
        <el-table-column prop="name" label="姓名" width="100" />
        <el-table-column prop="name_en" label="英文名" width="120" />
        <el-table-column prop="title" label="职称" width="100" align="center">
          <template #default="scope">
            <el-tag :type="getTitleType(scope.row.title)" size="small">
              {{ scope.row.title }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="position" label="职务" width="150" show-overflow-tooltip />
        <el-table-column prop="email" label="邮箱" width="180" />
        <el-table-column prop="phone" label="电话" width="140" />
        <el-table-column prop="office" label="办公室" width="120" />
        <el-table-column prop="research_interests" label="研究方向" width="200" show-overflow-tooltip />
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
      :title="isEdit ? '编辑教师' : '新增教师'"
      width="800px"
      :close-on-click-modal="false"
    >
      <el-scrollbar max-height="500px">
        <el-form
          ref="formRef"
          :model="form"
          :rules="rules"
          label-width="100px"
        >
          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="姓名" prop="name">
                <el-input v-model="form.name" placeholder="请输入姓名" />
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
              <el-form-item label="职称" prop="title">
                <el-select v-model="form.title" placeholder="请选择职称" style="width: 100%">
                  <el-option label="教授" value="教授" />
                  <el-option label="副教授" value="副教授" />
                  <el-option label="讲师" value="讲师" />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="职务" prop="position">
                <el-input v-model="form.position" placeholder="请输入职务" />
              </el-form-item>
            </el-col>
          </el-row>
          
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
          
          <el-form-item label="办公室" prop="office">
            <el-input v-model="form.office" placeholder="请输入办公室位置" />
          </el-form-item>
          
          <el-form-item label="研究方向" prop="research_interests">
            <el-input
              v-model="form.research_interests"
              type="textarea"
              :rows="2"
              placeholder="请输入研究方向"
            />
          </el-form-item>
          
          <el-form-item label="教育背景" prop="education">
            <el-input
              v-model="form.education"
              type="textarea"
              :rows="3"
              placeholder="请输入教育背景"
            />
          </el-form-item>
          
          <el-form-item label="工作经历" prop="experience">
            <el-input
              v-model="form.experience"
              type="textarea"
              :rows="3"
              placeholder="请输入工作经历"
            />
          </el-form-item>
          
          <el-form-item label="代表性论文" prop="publications">
            <el-input
              v-model="form.publications"
              type="textarea"
              :rows="3"
              placeholder="请输入代表性论文"
            />
          </el-form-item>
          
          <el-form-item label="科研项目" prop="projects">
            <el-input
              v-model="form.projects"
              type="textarea"
              :rows="3"
              placeholder="请输入科研项目"
            />
          </el-form-item>
          
          <el-form-item label="荣誉奖项" prop="honors">
            <el-input
              v-model="form.honors"
              type="textarea"
              :rows="3"
              placeholder="请输入荣誉奖项"
            />
          </el-form-item>
          
          <el-form-item label="个人主页" prop="personal_website">
            <el-input v-model="form.personal_website" placeholder="请输入个人主页URL" />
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
      title="教师详情"
      width="700px"
    >
      <div v-if="selectedTeacher" class="teacher-detail">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="姓名">{{ selectedTeacher.name }}</el-descriptions-item>
          <el-descriptions-item label="英文名">{{ selectedTeacher.name_en || '-' }}</el-descriptions-item>
          <el-descriptions-item label="职称">{{ selectedTeacher.title }}</el-descriptions-item>
          <el-descriptions-item label="职务">{{ selectedTeacher.position || '-' }}</el-descriptions-item>
          <el-descriptions-item label="邮箱">{{ selectedTeacher.email || '-' }}</el-descriptions-item>
          <el-descriptions-item label="电话">{{ selectedTeacher.phone || '-' }}</el-descriptions-item>
          <el-descriptions-item label="办公室" :span="2">{{ selectedTeacher.office || '-' }}</el-descriptions-item>
          <el-descriptions-item label="研究方向" :span="2">
            {{ selectedTeacher.research_interests || '-' }}
          </el-descriptions-item>
        </el-descriptions>
        
        <el-divider content-position="left">教育背景</el-divider>
        <div class="detail-content">
          {{ selectedTeacher.education || '暂无' }}
        </div>
        
        <el-divider content-position="left">工作经历</el-divider>
        <div class="detail-content">
          {{ selectedTeacher.experience || '暂无' }}
        </div>
        
        <el-divider content-position="left">代表性论文</el-divider>
        <div class="detail-content">
          {{ selectedTeacher.publications || '暂无' }}
        </div>
        
        <el-divider content-position="left">科研项目</el-divider>
        <div class="detail-content">
          {{ selectedTeacher.projects || '暂无' }}
        </div>
        
        <el-divider content-position="left">荣誉奖项</el-divider>
        <div class="detail-content">
          {{ selectedTeacher.honors || '暂无' }}
        </div>
        
        <el-divider v-if="selectedTeacher.personal_website" content-position="left">个人主页</el-divider>
        <div v-if="selectedTeacher.personal_website" class="detail-content">
          <el-link :href="selectedTeacher.personal_website" target="_blank">
            {{ selectedTeacher.personal_website }}
          </el-link>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox, type FormInstance, type FormRules } from 'element-plus'
import { Plus, Search, Refresh } from '@element-plus/icons-vue'
import { teacherApi } from '../../api'
import type { Teacher } from '../../types'

const loading = ref(false)
const submitLoading = ref(false)
const dialogVisible = ref(false)
const viewDialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref<FormInstance>()
const teacherList = ref<Teacher[]>([])
const total = ref(0)
const editId = ref<number | null>(null)
const selectedTeacher = ref<Teacher | null>(null)

const queryParams = reactive({
  page: 1,
  limit: 10,
  name: '',
  title: ''
})

const form = reactive({
  name: '',
  name_en: '',
  title: '',
  position: '',
  email: '',
  phone: '',
  office: '',
  research_interests: '',
  education: '',
  experience: '',
  publications: '',
  projects: '',
  honors: '',
  personal_website: ''
})

const rules: FormRules = {
  name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  title: [{ required: true, message: '请选择职称', trigger: 'change' }]
}

const getTitleType = (title: string) => {
  const map: Record<string, string> = {
    '教授': 'danger',
    '副教授': 'warning',
    '讲师': 'primary'
  }
  return map[title] || 'info'
}

const fetchData = async () => {
  loading.value = true
  try {
    const params: any = {
      skip: (queryParams.page - 1) * queryParams.limit,
      limit: queryParams.limit
    }
    if (queryParams.title) params.is_active = true
    
    const response = await teacherApi.getTeachers(params)
    teacherList.value = response.data
    total.value = response.data.length
  } catch {
    ElMessage.error('获取教师列表失败')
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  queryParams.page = 1
  fetchData()
}

const handleReset = () => {
  queryParams.name = ''
  queryParams.title = ''
  handleSearch()
}

const resetForm = () => {
  Object.assign(form, {
    name: '',
    name_en: '',
    title: '',
    position: '',
    email: '',
    phone: '',
    office: '',
    research_interests: '',
    education: '',
    experience: '',
    publications: '',
    projects: '',
    honors: '',
    personal_website: ''
  })
}

const handleAdd = () => {
  isEdit.value = false
  editId.value = null
  resetForm()
  dialogVisible.value = true
}

const handleView = (row: Teacher) => {
  selectedTeacher.value = row
  viewDialogVisible.value = true
}

const handleEdit = (row: Teacher) => {
  isEdit.value = true
  editId.value = row.id
  Object.assign(form, {
    name: row.name,
    name_en: row.name_en || '',
    title: row.title,
    position: row.position || '',
    email: row.email || '',
    phone: row.phone || '',
    office: row.office || '',
    research_interests: row.research_interests || '',
    education: row.education || '',
    experience: row.experience || '',
    publications: row.publications || '',
    projects: row.projects || '',
    honors: row.honors || '',
    personal_website: row.personal_website || ''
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
          title: form.title,
          position: form.position || undefined,
          email: form.email || undefined,
          phone: form.phone || undefined,
          office: form.office || undefined,
          research_interests: form.research_interests || undefined,
          education: form.education || undefined,
          experience: form.experience || undefined,
          publications: form.publications || undefined,
          projects: form.projects || undefined,
          honors: form.honors || undefined,
          personal_website: form.personal_website || undefined
        }
        
        if (isEdit.value && editId.value) {
          await teacherApi.updateTeacher(editId.value, submitData)
          ElMessage.success('更新成功')
        } else {
          await teacherApi.createTeacher(submitData)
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

const handleDelete = (row: Teacher) => {
  ElMessageBox.confirm(`确定要删除教师 "${row.name}" 吗？`, '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await teacherApi.deleteTeacher(row.id)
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
.teacher-list-container {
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

.teacher-detail {
  line-height: 1.8;
}

.detail-content {
  white-space: pre-wrap;
  color: #606266;
  font-size: 14px;
}
</style>
