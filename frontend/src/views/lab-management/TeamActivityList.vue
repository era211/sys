<template>
  <div class="activity-list-container">
    <div class="page-header">
      <h2 class="page-title">团建活动管理</h2>
      <el-button type="primary" @click="handleAdd">
        <el-icon><Plus /></el-icon>
        新增活动
      </el-button>
    </div>

    <el-card class="filter-card">
      <el-form :inline="true" :model="queryParams">
        <el-form-item label="活动名称">
          <el-input v-model="queryParams.title" placeholder="请输入活动名称" clearable />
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
        :data="activityList"
        stripe
        style="width: 100%"
      >
        <el-table-column prop="id" label="ID" width="80" align="center" />
        <el-table-column prop="title" label="活动名称" min-width="200" />
        <el-table-column prop="activity_date" label="活动日期" width="120" align="center" />
        <el-table-column prop="location" label="活动地点" width="150" />
        <el-table-column prop="participants" label="参与人员" width="150" show-overflow-tooltip />
        <el-table-column prop="description" label="活动描述" min-width="250" show-overflow-tooltip />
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
      :title="isEdit ? '编辑活动' : '新增活动'"
      width="700px"
      :close-on-click-modal="false"
    >
      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-width="100px"
      >
        <el-form-item label="活动名称" prop="title">
          <el-input v-model="form.title" placeholder="请输入活动名称" />
        </el-form-item>
        
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="活动日期" prop="activity_date">
              <el-date-picker
                v-model="form.activity_date"
                type="date"
                placeholder="选择活动日期"
                value-format="YYYY-MM-DD"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="活动地点" prop="location">
              <el-input v-model="form.location" placeholder="请输入活动地点" />
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-form-item label="参与人员" prop="participants">
          <el-input v-model="form.participants" placeholder="请输入参与人员" />
        </el-form-item>
        
        <el-form-item label="活动描述" prop="description">
          <el-input
            v-model="form.description"
            type="textarea"
            :rows="4"
            placeholder="请输入活动描述"
          />
        </el-form-item>
        
        <el-form-item label="照片链接" prop="image_urls">
          <el-input
            v-model="form.image_urls"
            type="textarea"
            :rows="2"
            placeholder="请输入照片URL，多个用逗号分隔"
          />
        </el-form-item>
        
        <el-form-item label="排序" prop="sort_order">
          <el-input-number v-model="form.sort_order" :min="0" :max="999" />
        </el-form-item>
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
      title="活动详情"
      width="600px"
    >
      <div v-if="selectedActivity" class="activity-detail">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="活动名称" :span="2">{{ selectedActivity.title }}</el-descriptions-item>
          <el-descriptions-item label="活动日期">{{ selectedActivity.activity_date || '-' }}</el-descriptions-item>
          <el-descriptions-item label="活动地点">{{ selectedActivity.location || '-' }}</el-descriptions-item>
          <el-descriptions-item label="参与人员" :span="2">{{ selectedActivity.participants || '-' }}</el-descriptions-item>
        </el-descriptions>
        
        <el-divider content-position="left">活动描述</el-divider>
        <div class="detail-content">
          {{ selectedActivity.description || '暂无' }}
        </div>
        
        <el-divider v-if="selectedActivity.image_urls" content-position="left">活动照片</el-divider>
        <div v-if="selectedActivity.image_urls" class="photo-gallery">
          <el-tag
            v-for="(url, index) in selectedActivity.image_urls.split(',')"
            :key="index"
            class="photo-tag"
          >
            照片 {{ index + 1 }}
          </el-tag>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox, type FormInstance, type FormRules } from 'element-plus'
import { Plus, Search, Refresh } from '@element-plus/icons-vue'
import { teamActivityApi } from '../../api'
import type { TeamActivity } from '../../types'

const loading = ref(false)
const submitLoading = ref(false)
const dialogVisible = ref(false)
const viewDialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref<FormInstance>()
const activityList = ref<TeamActivity[]>([])
const total = ref(0)
const editId = ref<number | null>(null)
const selectedActivity = ref<TeamActivity | null>(null)

const queryParams = reactive({
  page: 1,
  limit: 10,
  title: ''
})

const form = reactive({
  title: '',
  activity_date: '',
  location: '',
  participants: '',
  description: '',
  image_urls: '',
  sort_order: 0
})

const rules: FormRules = {
  title: [{ required: true, message: '请输入活动名称', trigger: 'blur' }],
  activity_date: [{ required: true, message: '请选择活动日期', trigger: 'change' }]
}

const fetchData = async () => {
  loading.value = true
  try {
    const params: any = {
      skip: (queryParams.page - 1) * queryParams.limit,
      limit: queryParams.limit
    }
    if (queryParams.title) params.title = queryParams.title
    
    const response = await teamActivityApi.getTeamActivities(params)
    activityList.value = response.data
    total.value = response.data.length
  } catch {
    ElMessage.error('获取团建活动列表失败')
    activityList.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  queryParams.page = 1
  fetchData()
}

const handleReset = () => {
  queryParams.title = ''
  handleSearch()
}

const resetForm = () => {
  Object.assign(form, {
    title: '',
    activity_date: '',
    location: '',
    participants: '',
    description: '',
    image_urls: '',
    sort_order: 0
  })
}

const handleAdd = () => {
  isEdit.value = false
  editId.value = null
  resetForm()
  dialogVisible.value = true
}

const handleView = (row: TeamActivity) => {
  selectedActivity.value = row
  viewDialogVisible.value = true
}

const handleEdit = (row: TeamActivity) => {
  isEdit.value = true
  editId.value = row.id
  Object.assign(form, {
    title: row.title,
    activity_date: row.activity_date || '',
    location: row.location || '',
    participants: row.participants || '',
    description: row.description || '',
    image_urls: row.image_urls || '',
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
          title: form.title,
          activity_date: form.activity_date || undefined,
          location: form.location || undefined,
          participants: form.participants || undefined,
          description: form.description || undefined,
          image_urls: form.image_urls || undefined,
          sort_order: form.sort_order
        }
        
        if (isEdit.value && editId.value) {
          await teamActivityApi.updateTeamActivity(editId.value, submitData)
          ElMessage.success('更新成功')
        } else {
          await teamActivityApi.createTeamActivity(submitData)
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

const handleDelete = (row: TeamActivity) => {
  ElMessageBox.confirm(`确定要删除活动 "${row.title}" 吗？`, '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await teamActivityApi.deleteTeamActivity(row.id)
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
.activity-list-container {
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

.activity-detail {
  line-height: 1.8;
}

.detail-content {
  color: #606266;
  font-size: 14px;
  white-space: pre-wrap;
}

.photo-tag {
  margin-right: 8px;
  margin-bottom: 4px;
}
</style>
