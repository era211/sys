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
              <el-input v-model="form.advisor" placeholder="请输入导师姓名" />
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
            :rows="3"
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
            <el-form-item label="预计毕业" prop="expected_graduation_date">
              <el-date-picker
                v-model="form.expected_graduation_date"
                type="date"
                placeholder="选择预计毕业日期"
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
        <el-descriptions :column="2" border>
          <el-descriptions-item label="姓名">{{ selectedMember.name }}</el-descriptions-item>
          <el-descriptions-item label="学号">{{ selectedMember.student_id }}</el-descriptions-item>
          <el-descriptions-item label="学历">
            <el-tag :type="getDegreeType(selectedMember.degree)" size="small">
              {{ selectedMember.degree }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="年级">{{ selectedMember.grade || '-' }}</el-descriptions-item>
          <el-descriptions-item label="专业">{{ selectedMember.major || '-' }}</el-descriptions-item>
          <el-descriptions-item label="导师">{{ selectedMember.advisor || '-' }}</el-descriptions-item>
          <el-descriptions-item label="研究课题" :span="2">{{ selectedMember.research_topic || '-' }}</el-descriptions-item>
          <el-descriptions-item label="邮箱">{{ selectedMember.email || '-' }}</el-descriptions-item>
          <el-descriptions-item label="电话">{{ selectedMember.phone || '-' }}</el-descriptions-item>
          <el-descriptions-item label="入学日期">{{ selectedMember.enrollment_date || '-' }}</el-descriptions-item>
          <el-descriptions-item label="预计毕业">{{ selectedMember.expected_graduation_date || '-' }}</el-descriptions-item>
          <el-descriptions-item label="状态" :span="2">
            <el-tag :type="getStatusType(selectedMember.status)" size="small">
              {{ getStatusText(selectedMember.status) }}
            </el-tag>
          </el-descriptions-item>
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
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox, type FormInstance, type FormRules } from 'element-plus'
import { Plus, Search, Refresh } from '@element-plus/icons-vue'
import { labMemberApi } from '../../api'
import type { LabMember } from '../../types'

const loading = ref(false)
const submitLoading = ref(false)
const dialogVisible = ref(false)
const viewDialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref<FormInstance>()
const memberList = ref<LabMember[]>([])
const total = ref(0)
const editId = ref<number | null>(null)
const selectedMember = ref<LabMember | null>(null)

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
  degree: '硕士',
  grade: '',
  major: '',
  advisor: '',
  research_topic: '',
  email: '',
  phone: '',
  bio: '',
  enrollment_date: '',
  expected_graduation_date: '',
  status: 'active',
  sort_order: 0
})

const rules: FormRules = {
  name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  student_id: [{ required: true, message: '请输入学号', trigger: 'blur' }],
  degree: [{ required: true, message: '请选择学历', trigger: 'change' }]
}

const getDegreeType = (degree: string) => {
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
    memberList.value = response.data
    total.value = response.data.length
  } catch {
    ElMessage.error('获取实验室成员列表失败')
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
  queryParams.degree = ''
  queryParams.status = ''
  handleSearch()
}

const resetForm = () => {
  Object.assign(form, {
    name: '',
    student_id: '',
    degree: '硕士',
    grade: '',
    major: '',
    advisor: '',
    research_topic: '',
    email: '',
    phone: '',
    bio: '',
    enrollment_date: '',
    expected_graduation_date: '',
    status: 'active',
    sort_order: 0
  })
}

const handleAdd = () => {
  isEdit.value = false
  editId.value = null
  resetForm()
  dialogVisible.value = true
}

const handleView = (row: LabMember) => {
  selectedMember.value = row
  viewDialogVisible.value = true
}

const handleEdit = (row: LabMember) => {
  isEdit.value = true
  editId.value = row.id
  Object.assign(form, {
    name: row.name,
    student_id: row.student_id,
    degree: row.degree || '硕士',
    grade: row.grade || '',
    major: row.major || '',
    advisor: row.advisor || '',
    research_topic: row.research_topic || '',
    email: row.email || '',
    phone: row.phone || '',
    bio: row.bio || '',
    enrollment_date: row.enrollment_date || '',
    expected_graduation_date: row.expected_graduation_date || '',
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
          degree: form.degree,
          grade: form.grade || undefined,
          major: form.major || undefined,
          advisor: form.advisor || undefined,
          research_topic: form.research_topic || undefined,
          email: form.email || undefined,
          phone: form.phone || undefined,
          bio: form.bio || undefined,
          enrollment_date: form.enrollment_date || undefined,
          expected_graduation_date: form.expected_graduation_date || undefined,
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
</style>
