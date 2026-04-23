<template>
  <div class="experiment-list-container">
    <div class="page-header">
      <h2 class="page-title">实验记录</h2>
      <el-button type="primary" @click="handleAdd">
        <el-icon><Plus /></el-icon>
        新建实验
      </el-button>
    </div>

    <el-card class="filter-card">
      <el-form :inline="true" :model="queryParams">
        <el-form-item label="状态">
          <el-select v-model="queryParams.status" placeholder="请选择状态" clearable>
            <el-option label="草稿" value="draft" />
            <el-option label="进行中" value="in_progress" />
            <el-option label="已完成" value="completed" />
            <el-option label="已发布" value="published" />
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
      <el-col :xs="24" :sm="12" :md="8" :lg="6" v-for="exp in experimentList" :key="exp.id">
        <el-card class="experiment-card" shadow="hover">
          <div class="exp-header">
            <h3 class="exp-title">{{ exp.title }}</h3>
            <el-tag :type="getStatusType(exp.status)" size="small">
              {{ getStatusText(exp.status) }}
            </el-tag>
          </div>
          <div class="exp-meta">
            <span class="meta-item">
              <el-icon><User /></el-icon>
              {{ exp.user?.name || '-' }}
            </span>
            <span class="meta-item">
              <el-icon><OfficeBuilding /></el-icon>
              {{ exp.laboratory?.name || '-' }}
            </span>
          </div>
          <p class="exp-desc" v-if="exp.purpose">
            <strong>实验目的：</strong>{{ exp.purpose }}
          </p>
          <p class="exp-desc" v-else-if="exp.content">
            {{ exp.content }}
          </p>
          <div class="exp-dates">
            <span v-if="exp.start_date">开始: {{ exp.start_date }}</span>
            <span v-if="exp.end_date">结束: {{ exp.end_date }}</span>
          </div>
          <div class="exp-actions">
            <el-button type="primary" text @click="handleView(exp)">详情</el-button>
            <el-button type="primary" text @click="handleEdit(exp)">编辑</el-button>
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

    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑实验' : '新建实验'" width="700px">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
        <el-form-item label="实验标题" prop="title">
          <el-input v-model="form.title" placeholder="请输入实验标题" />
        </el-form-item>
        <el-form-item label="实验目的" prop="purpose">
          <el-input v-model="form.purpose" type="textarea" :rows="2" placeholder="请输入实验目的" />
        </el-form-item>
        <el-form-item label="实验假设" prop="hypothesis">
          <el-input v-model="form.hypothesis" type="textarea" :rows="2" placeholder="请输入实验假设" />
        </el-form-item>
        <el-form-item label="实验步骤" prop="procedure">
          <el-input v-model="form.procedure" type="textarea" :rows="3" placeholder="请输入实验步骤" />
        </el-form-item>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="开始日期" prop="start_date">
              <el-date-picker
                v-model="form.start_date"
                type="date"
                placeholder="请选择开始日期"
                value-format="YYYY-MM-DD"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="结束日期" prop="end_date">
              <el-date-picker
                v-model="form.end_date"
                type="date"
                placeholder="请选择结束日期"
                value-format="YYYY-MM-DD"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
        </el-row>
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
        <el-form-item label="状态" prop="status">
          <el-select v-model="form.status" placeholder="请选择状态" style="width: 100%">
            <el-option label="草稿" value="draft" />
            <el-option label="进行中" value="in_progress" />
            <el-option label="已完成" value="completed" />
            <el-option label="已发布" value="published" />
          </el-select>
        </el-form-item>
        <el-form-item label="实验结果" prop="result">
          <el-input v-model="form.result" type="textarea" :rows="3" placeholder="请输入实验结果" />
        </el-form-item>
        <el-form-item label="实验结论" prop="conclusion">
          <el-input v-model="form.conclusion" type="textarea" :rows="3" placeholder="请输入实验结论" />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" :loading="submitLoading" @click="handleSubmit">确定</el-button>
        </span>
      </template>
    </el-dialog>

    <el-dialog v-model="detailVisible" title="实验详情" width="800px">
      <el-descriptions :column="2" border v-if="currentExperiment">
        <el-descriptions-item label="实验标题" :span="2">{{ currentExperiment.title }}</el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="getStatusType(currentExperiment.status || '')">{{ getStatusText(currentExperiment.status || '') }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="创建人">{{ currentExperiment.user?.name || '-' }}</el-descriptions-item>
        <el-descriptions-item label="实验室">{{ currentExperiment.laboratory?.name || '-' }}</el-descriptions-item>
        <el-descriptions-item label="开始日期">{{ currentExperiment.start_date || '-' }}</el-descriptions-item>
        <el-descriptions-item label="结束日期">{{ currentExperiment.end_date || '-' }}</el-descriptions-item>
      </el-descriptions>
      
      <el-divider content-position="left">实验详情</el-divider>
      
      <div class="detail-section" v-if="currentExperiment.purpose">
        <h4>实验目的</h4>
        <p>{{ currentExperiment.purpose }}</p>
      </div>
      <div class="detail-section" v-if="currentExperiment.hypothesis">
        <h4>实验假设</h4>
        <p>{{ currentExperiment.hypothesis }}</p>
      </div>
      <div class="detail-section" v-if="currentExperiment.procedure">
        <h4>实验步骤</h4>
        <p>{{ currentExperiment.procedure }}</p>
      </div>
      <div class="detail-section" v-if="currentExperiment.result">
        <h4>实验结果</h4>
        <p>{{ currentExperiment.result }}</p>
      </div>
      <div class="detail-section" v-if="currentExperiment.conclusion">
        <h4>实验结论</h4>
        <p>{{ currentExperiment.conclusion }}</p>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, type FormInstance, type FormRules } from 'element-plus'
import { Plus, Search, User, OfficeBuilding } from '@element-plus/icons-vue'
import { useUserStore } from '../../stores'
import { experimentApi, labApi } from '../../api'
import type { Experiment, Laboratory } from '../../types'

const userStore = useUserStore()

const loading = ref(false)
const submitLoading = ref(false)
const dialogVisible = ref(false)
const detailVisible = ref(false)
const isEdit = ref(false)
const formRef = ref<FormInstance>()
const experimentList = ref<Experiment[]>([])
const labList = ref<Laboratory[]>([])
const total = ref(0)
const editId = ref<number | null>(null)
const currentExperiment = ref<Experiment | null>(null)

const queryParams = reactive({
  page: 1,
  limit: 8,
  status: ''
})

const form = reactive({
  title: '',
  purpose: '',
  hypothesis: '',
  procedure: '',
  result: '',
  conclusion: '',
  status: 'draft',
  start_date: '',
  end_date: '',
  laboratory_id: null as number | null
})

const rules: FormRules = {
  title: [{ required: true, message: '请输入实验标题', trigger: 'blur' }]
}

const getStatusType = (status: string) => {
  const map: Record<string, string> = {
    draft: 'info',
    in_progress: 'primary',
    completed: 'success',
    published: 'success'
  }
  return map[status] || 'info'
}

const getStatusText = (status: string) => {
  const map: Record<string, string> = {
    draft: '草稿',
    in_progress: '进行中',
    completed: '已完成',
    published: '已发布'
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
    
    const [expResponse, labResponse] = await Promise.all([
      userStore.isTeacher ? experimentApi.getExperiments(params) : experimentApi.getMyExperiments(params),
      labApi.getLaboratories()
    ])
    
    experimentList.value = expResponse.data
    labList.value = labResponse.data
    total.value = expResponse.data.length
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
    hypothesis: '',
    procedure: '',
    result: '',
    conclusion: '',
    status: 'draft',
    start_date: '',
    end_date: '',
    laboratory_id: null
  })
  dialogVisible.value = true
}

const handleEdit = (row: Experiment) => {
  isEdit.value = true
  editId.value = row.id
  Object.assign(form, {
    title: row.title,
    purpose: row.purpose || '',
    hypothesis: row.hypothesis || '',
    procedure: row.procedure || '',
    result: row.result || '',
    conclusion: row.conclusion || '',
    status: row.status,
    start_date: row.start_date || '',
    end_date: row.end_date || '',
    laboratory_id: row.laboratory_id || null
  })
  dialogVisible.value = true
}

const handleView = (row: Experiment) => {
  currentExperiment.value = row
  detailVisible.value = true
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
          hypothesis: form.hypothesis || undefined,
          procedure: form.procedure || undefined,
          result: form.result || undefined,
          conclusion: form.conclusion || undefined,
          status: form.status,
          start_date: form.start_date || undefined,
          end_date: form.end_date || undefined,
          laboratory_id: form.laboratory_id || undefined
        }
        
        if (isEdit.value && editId.value) {
          await experimentApi.updateExperiment(editId.value, submitData)
          ElMessage.success('更新成功')
        } else {
          await experimentApi.createExperiment(submitData)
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
.experiment-list-container {
  max-width: 1400px;
}

.filter-card {
  margin-bottom: 20px;
  border-radius: 12px;
  border: none;
}

.experiment-card {
  margin-bottom: 20px;
  border-radius: 12px;
  border: none;
  transition: all 0.3s;
}

.experiment-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
}

.exp-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 12px;
}

.exp-title {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  margin: 0;
  flex: 1;
  margin-right: 12px;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.exp-meta {
  display: flex;
  gap: 16px;
  margin-bottom: 12px;
  font-size: 13px;
  color: #606266;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 4px;
}

.exp-desc {
  font-size: 13px;
  color: #606266;
  margin: 0 0 12px 0;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
}

.exp-dates {
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  color: #909399;
  margin-bottom: 12px;
  padding-top: 12px;
  border-top: 1px solid #ebeef5;
}

.exp-actions {
  display: flex;
  gap: 12px;
}

.pagination-container {
  display: flex;
  justify-content: center;
  padding-top: 20px;
}

.detail-section {
  margin-bottom: 20px;
}

.detail-section h4 {
  font-size: 14px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 8px 0;
}

.detail-section p {
  font-size: 14px;
  color: #606266;
  margin: 0;
  line-height: 1.8;
}
</style>