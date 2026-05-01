<template>
  <div class="paper-container">
    <div class="page-header">
      <h2 class="page-title">学生论文管理</h2>
      <div class="header-actions">
        <el-button v-if="canCreatePaper" type="primary" @click="handleAdd">
          <el-icon><Plus /></el-icon>
          新增论文
        </el-button>
      </div>
    </div>

    <el-row :gutter="20" class="stats-row">
      <el-col :span="4">
        <el-card class="stats-card total-card">
          <div class="stats-content">
            <div class="stats-icon total-icon">
              <el-icon><Document /></el-icon>
            </div>
            <div class="stats-info">
              <div class="stats-value">{{ stats.total_papers }}</div>
              <div class="stats-label">论文总数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="4">
        <el-card class="stats-card thesis-card">
          <div class="stats-content">
            <div class="stats-icon thesis-icon">
              <el-icon><Reading /></el-icon>
            </div>
            <div class="stats-info">
              <div class="stats-value">{{ stats.thesis_count }}</div>
              <div class="stats-label">毕业论文</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="4">
        <el-card class="stats-card paper-card">
          <div class="stats-content">
            <div class="stats-icon paper-icon">
              <el-icon><Files /></el-icon>
            </div>
            <div class="stats-info">
              <div class="stats-value">{{ stats.paper_count }}</div>
              <div class="stats-label">发表论文</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="4">
        <el-card class="stats-card draft-card">
          <div class="stats-content">
            <div class="stats-icon draft-icon">
              <el-icon><EditPen /></el-icon>
            </div>
            <div class="stats-info">
              <div class="stats-value">{{ stats.draft_count }}</div>
              <div class="stats-label">草稿状态</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="4">
        <el-card class="stats-card submitted-card">
          <div class="stats-content">
            <div class="stats-icon submitted-icon">
              <el-icon><Upload /></el-icon>
            </div>
            <div class="stats-info">
              <div class="stats-value">{{ stats.submitted_count }}</div>
              <div class="stats-label">已提交</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="4">
        <el-card class="stats-card published-card">
          <div class="stats-content">
            <div class="stats-icon published-icon">
              <el-icon><Trophy /></el-icon>
            </div>
            <div class="stats-info">
              <div class="stats-value">{{ stats.published_count }}</div>
              <div class="stats-label">已发表</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-card class="filter-card">
      <el-form :inline="true" :model="queryParams">
        <el-form-item label="论文类型">
          <el-select v-model="queryParams.paper_type" placeholder="全部类型" clearable>
            <el-option label="毕业论文" value="thesis" />
            <el-option label="发表论文" value="paper" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="queryParams.status" placeholder="全部状态" clearable>
            <el-option label="草稿" value="draft" />
            <el-option label="已提交" value="submitted" />
            <el-option label="已发表" value="published" />
            <el-option label="已拒绝" value="rejected" />
          </el-select>
        </el-form-item>
        <el-form-item label="日期范围">
          <el-date-picker
            v-model="dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            value-format="YYYY-MM-DD"
          />
        </el-form-item>
        <el-form-item label="关键词">
          <el-input v-model="queryParams.keyword" placeholder="标题/作者/关键词" clearable style="width: 200px" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="fetchData">
            <el-icon><Search /></el-icon>
            搜索
          </el-button>
          <el-button @click="resetQuery">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card class="table-card">
      <el-table v-loading="loading" :data="paperList" stripe>
        <el-table-column prop="id" label="ID" width="70" />
        <el-table-column prop="title" label="论文标题" min-width="200" show-overflow-tooltip />
        <el-table-column prop="authors" label="作者" width="120" show-overflow-tooltip />
        <el-table-column prop="paper_type" label="类型" width="100" align="center">
          <template #default="scope">
            <el-tag :type="scope.row.paper_type === 'thesis' ? 'warning' : 'primary'" size="small">
              {{ scope.row.paper_type === 'thesis' ? '毕业论文' : '发表论文' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="publication" label="发表刊物" width="150" show-overflow-tooltip />
        <el-table-column prop="publication_date" label="发表日期" width="110" />
        <el-table-column prop="status" label="状态" width="90" align="center">
          <template #default="scope">
            <el-tag :type="getStatusType(scope.row.status)" size="small">
              {{ getStatusText(scope.row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="files" label="附件" width="80" align="center">
          <template #default="scope">
            <span v-if="scope.row.files && scope.row.files.length > 0">
              <el-icon color="#409eff"><Document /></el-icon>
              <span style="margin-left: 4px">{{ scope.row.files.length }}</span>
            </span>
            <span v-else style="color: #909399">-</span>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="160">
          <template #default="scope">
            {{ formatDate(scope.row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="280" fixed="right" align="center">
          <template #default="scope">
            <el-button type="primary" link @click="handleView(scope.row)">详情</el-button>
            <el-button v-if="canEditPaper" type="primary" link @click="handleEdit(scope.row)">编辑</el-button>
            <el-button v-if="canEditPaper" type="primary" link @click="handleUploadFile(scope.row)">上传附件</el-button>
            <el-button v-if="canDeletePaper" type="danger" link @click="handleDelete(scope.row)">删除</el-button>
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

    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑论文' : '新增论文'" width="800px">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
        <el-form-item label="论文标题" prop="title">
          <el-input v-model="form.title" placeholder="请输入论文标题" />
        </el-form-item>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="论文类型" prop="paper_type">
              <el-radio-group v-model="form.paper_type">
                <el-radio value="thesis">毕业论文</el-radio>
                <el-radio value="paper">发表论文</el-radio>
              </el-radio-group>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="状态" prop="status">
              <el-select v-model="form.status" placeholder="请选择状态" style="width: 100%">
                <el-option label="草稿" value="draft" />
                <el-option label="已提交" value="submitted" />
                <el-option label="已发表" value="published" />
                <el-option label="已拒绝" value="rejected" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="作者" prop="authors">
              <el-input v-model="form.authors" placeholder="请输入作者" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="发表日期" prop="publication_date">
              <el-date-picker
                v-model="form.publication_date"
                type="date"
                placeholder="请选择发表日期"
                value-format="YYYY-MM-DD"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="发表刊物" prop="publication">
              <el-input v-model="form.publication" placeholder="请输入发表刊物" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="期刊" prop="journal">
              <el-input v-model="form.journal" placeholder="请输入期刊" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="卷" prop="volume">
              <el-input v-model="form.volume" placeholder="卷" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="期" prop="issue">
              <el-input v-model="form.issue" placeholder="期" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="页码" prop="pages">
              <el-input v-model="form.pages" placeholder="页码" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="DOI" prop="doi">
              <el-input v-model="form.doi" placeholder="请输入DOI" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="关键词" prop="keywords">
              <el-input v-model="form.keywords" placeholder="请输入关键词，多个用逗号分隔" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="摘要" prop="abstract">
          <el-input v-model="form.abstract" type="textarea" :rows="3" placeholder="请输入论文摘要" />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" :loading="submitLoading" @click="handleSubmit">确定</el-button>
        </span>
      </template>
    </el-dialog>

    <el-dialog v-model="detailVisible" title="论文详情" width="900px">
      <el-descriptions :column="2" border v-if="currentPaper">
        <el-descriptions-item label="论文标题" :span="2">{{ currentPaper.title }}</el-descriptions-item>
        <el-descriptions-item label="类型">
          <el-tag :type="currentPaper.paper_type === 'thesis' ? 'warning' : 'primary'" size="small">
            {{ currentPaper.paper_type === 'thesis' ? '毕业论文' : '发表论文' }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="getStatusType(currentPaper.status)" size="small">
            {{ getStatusText(currentPaper.status) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="作者">{{ currentPaper.authors || '-' }}</el-descriptions-item>
        <el-descriptions-item label="发表日期">{{ currentPaper.publication_date || '-' }}</el-descriptions-item>
        <el-descriptions-item label="发表刊物">{{ currentPaper.publication || '-' }}</el-descriptions-item>
        <el-descriptions-item label="期刊">{{ currentPaper.journal || '-' }}</el-descriptions-item>
        <el-descriptions-item label="卷/期/页码">
          {{ [currentPaper.volume, currentPaper.issue, currentPaper.pages].filter(Boolean).join('/') || '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="DOI">{{ currentPaper.doi || '-' }}</el-descriptions-item>
        <el-descriptions-item label="关键词">{{ currentPaper.keywords || '-' }}</el-descriptions-item>
        <el-descriptions-item label="创建人">{{ currentPaper.creator?.name || '-' }}</el-descriptions-item>
        <el-descriptions-item label="创建时间">{{ formatDate(currentPaper.created_at) }}</el-descriptions-item>
        <el-descriptions-item label="摘要" :span="2">{{ currentPaper.abstract || '-' }}</el-descriptions-item>
      </el-descriptions>

      <el-divider content-position="left">附件列表</el-divider>
      <el-table v-if="currentPaper.files && currentPaper.files.length > 0" :data="currentPaper.files" size="small">
        <el-table-column prop="filename" label="文件名" min-width="200" />
        <el-table-column prop="file_size" label="大小" width="100">
          <template #default="scope">
            {{ formatFileSize(scope.row.file_size) }}
          </template>
        </el-table-column>
        <el-table-column prop="description" label="描述" min-width="150" show-overflow-tooltip />
        <el-table-column prop="created_at" label="上传时间" width="160">
          <template #default="scope">
            {{ formatDate(scope.row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="120" align="center">
          <template #default="scope">
            <el-button type="primary" link size="small" @click="handleDownloadFile(scope.row)">下载</el-button>
            <el-button v-if="canDeletePaper" type="danger" link size="small" @click="handleDeleteFile(scope.row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
      <el-empty v-else description="暂无附件" />
    </el-dialog>

    <el-dialog v-model="uploadDialogVisible" title="上传PDF附件" width="500px">
      <el-upload
        ref="uploadRef"
        :auto-upload="false"
        :limit="1"
        accept=".pdf"
        :on-change="handleFileChange"
        :on-exceed="handleFileExceed"
        drag
      >
        <el-icon class="el-icon--upload"><UploadFilled /></el-icon>
        <div class="el-upload__text">
          将PDF文件拖到此处，或<em>点击上传</em>
        </div>
        <template #tip>
          <div class="el-upload__tip">
            只能上传PDF文件，且不超过50MB
          </div>
        </template>
      </el-upload>
      <el-form style="margin-top: 20px;">
        <el-form-item label="文件描述">
          <el-input v-model="uploadDescription" placeholder="请输入文件描述（可选）" />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="uploadDialogVisible = false">取消</el-button>
          <el-button type="primary" :loading="uploadLoading" @click="handleUploadSubmit">上传</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { ElMessage, ElMessageBox, type FormInstance, type FormRules, type UploadFile } from 'element-plus'
import {
  Plus, Search, Document, Reading, Files, EditPen, Upload, Trophy,
  UploadFilled
} from '@element-plus/icons-vue'
import { useUserStore } from '../../stores'
import { paperApi } from '../../api'
import type { Paper, PaperFile, PaperStats, PaperCreate, PaperUpdate } from '../../types'
import * as permissionUtils from '../../utils/permissions'

const userStore = useUserStore()

const canCreatePaper = computed(() =>
  userStore.userInfo?.role
    ? permissionUtils.canCreate(userStore.userInfo.role, permissionUtils.Module.PAPERS)
    : false
)
const canEditPaper = computed(() =>
  userStore.userInfo?.role
    ? permissionUtils.canEdit(userStore.userInfo.role, permissionUtils.Module.PAPERS)
    : false
)
const canDeletePaper = computed(() =>
  userStore.userInfo?.role
    ? permissionUtils.canDelete(userStore.userInfo.role, permissionUtils.Module.PAPERS)
    : false
)

const loading = ref(false)
const submitLoading = ref(false)
const uploadLoading = ref(false)
const dialogVisible = ref(false)
const detailVisible = ref(false)
const uploadDialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref<FormInstance>()
const uploadRef = ref()
const paperList = ref<Paper[]>([])
const total = ref(0)
const editId = ref<number | null>(null)
const currentPaper = ref<Paper | null>(null)
const currentUploadPaperId = ref<number | null>(null)
const dateRange = ref<string[]>([])
const selectedFile = ref<UploadFile | null>(null)
const uploadDescription = ref('')

const stats = ref<PaperStats>({
  total_papers: 0,
  thesis_count: 0,
  paper_count: 0,
  draft_count: 0,
  submitted_count: 0,
  published_count: 0
})

const queryParams = reactive({
  page: 1,
  limit: 10,
  paper_type: '',
  status: '',
  date_from: '',
  date_to: '',
  keyword: '',
  sort_by: 'created_at',
  sort_order: 'desc'
})

const form = reactive<PaperCreate>({
  title: '',
  authors: '',
  paper_type: 'paper',
  abstract: '',
  keywords: '',
  publication: '',
  publication_date: undefined,
  journal: '',
  volume: '',
  issue: '',
  pages: '',
  doi: '',
  student_id: undefined,
  advisor_id: undefined,
  lab_profile_id: undefined,
  status: 'draft'
})

const rules: FormRules = {
  title: [{ required: true, message: '请输入论文标题', trigger: 'blur' }],
  paper_type: [{ required: true, message: '请选择论文类型', trigger: 'change' }]
}

watch(dateRange, (newVal) => {
  if (newVal && newVal.length === 2) {
    queryParams.date_from = newVal[0]
    queryParams.date_to = newVal[1]
  } else {
    queryParams.date_from = ''
    queryParams.date_to = ''
  }
})

const getStatusType = (status: string) => {
  const map: Record<string, string> = {
    draft: 'info',
    submitted: 'warning',
    published: 'success',
    rejected: 'danger'
  }
  return map[status] || 'info'
}

const getStatusText = (status: string) => {
  const map: Record<string, string> = {
    draft: '草稿',
    submitted: '已提交',
    published: '已发表',
    rejected: '已拒绝'
  }
  return map[status] || status
}

const formatDate = (dateStr?: string) => {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

const formatFileSize = (bytes: number) => {
  if (bytes === 0) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
}

const fetchStats = async () => {
  try {
    const params: any = {}
    if (queryParams.paper_type) params.paper_type = queryParams.paper_type

    const response = await paperApi.getStats(params)
    stats.value = response.data
  } catch (error) {
    console.error('获取统计数据失败')
  }
}

const fetchData = async () => {
  loading.value = true
  try {
    const params: any = {
      skip: (queryParams.page - 1) * queryParams.limit,
      limit: queryParams.limit,
      sort_by: queryParams.sort_by,
      sort_order: queryParams.sort_order
    }
    if (queryParams.paper_type) params.paper_type = queryParams.paper_type
    if (queryParams.status) params.status = queryParams.status
    if (queryParams.date_from) params.date_from = queryParams.date_from
    if (queryParams.date_to) params.date_to = queryParams.date_to
    if (queryParams.keyword) params.keyword = queryParams.keyword

    const response = await paperApi.getPapers(params)
    paperList.value = response.data
    total.value = response.data.length
  } catch (error) {
    ElMessage.error('获取论文列表失败')
  } finally {
    loading.value = false
  }
}

const resetQuery = () => {
  queryParams.paper_type = ''
  queryParams.status = ''
  queryParams.date_from = ''
  queryParams.date_to = ''
  queryParams.keyword = ''
  queryParams.page = 1
  dateRange.value = []
  fetchData()
  fetchStats()
}

const handleAdd = () => {
  isEdit.value = false
  editId.value = null
  Object.assign(form, {
    title: '',
    authors: '',
    paper_type: 'paper',
    abstract: '',
    keywords: '',
    publication: '',
    publication_date: undefined,
    journal: '',
    volume: '',
    issue: '',
    pages: '',
    doi: '',
    student_id: undefined,
    advisor_id: undefined,
    lab_profile_id: undefined,
    status: 'draft'
  })
  dialogVisible.value = true
}

const handleEdit = (row: Paper) => {
  isEdit.value = true
  editId.value = row.id
  Object.assign(form, {
    title: row.title,
    authors: row.authors || '',
    paper_type: row.paper_type,
    abstract: row.abstract || '',
    keywords: row.keywords || '',
    publication: row.publication || '',
    publication_date: row.publication_date,
    journal: row.journal || '',
    volume: row.volume || '',
    issue: row.issue || '',
    pages: row.pages || '',
    doi: row.doi || '',
    student_id: row.student_id,
    advisor_id: row.advisor_id,
    lab_profile_id: row.lab_profile_id,
    status: row.status
  })
  dialogVisible.value = true
}

const handleView = async (row: Paper) => {
  try {
    const response = await paperApi.getPaper(row.id)
    currentPaper.value = response.data
    detailVisible.value = true
  } catch (error) {
    ElMessage.error('获取论文详情失败')
  }
}

const handleDelete = (row: Paper) => {
  ElMessageBox.confirm('确定要删除这篇论文吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await paperApi.deletePaper(row.id)
      ElMessage.success('删除成功')
      fetchData()
      fetchStats()
    } catch (error: any) {
      ElMessage.error(error.response?.data?.detail || '删除失败')
    }
  }).catch(() => {})
}

const handleSubmit = async () => {
  if (!formRef.value) return

  await formRef.value.validate(async (valid) => {
    if (valid) {
      submitLoading.value = true
      try {
        if (isEdit.value && editId.value) {
          await paperApi.updatePaper(editId.value, form as PaperUpdate)
          ElMessage.success('更新成功')
        } else {
          await paperApi.createPaper(form)
          ElMessage.success('创建成功')
        }
        dialogVisible.value = false
        fetchData()
        fetchStats()
      } catch (error: any) {
        ElMessage.error(error.response?.data?.detail || '操作失败')
      } finally {
        submitLoading.value = false
      }
    }
  })
}

const handleUploadFile = (row: Paper) => {
  currentUploadPaperId.value = row.id
  selectedFile.value = null
  uploadDescription.value = ''
  uploadDialogVisible.value = true
}

const handleFileChange = (file: UploadFile) => {
  selectedFile.value = file
}

const handleFileExceed = () => {
  ElMessage.warning('只能上传一个文件')
}

const handleUploadSubmit = async () => {
  if (!selectedFile.value || !selectedFile.value.raw || !currentUploadPaperId.value) {
    ElMessage.warning('请选择要上传的文件')
    return
  }

  uploadLoading.value = true
  try {
    await paperApi.uploadFile(
      currentUploadPaperId.value,
      selectedFile.value.raw,
      uploadDescription.value
    )
    ElMessage.success('上传成功')
    uploadDialogVisible.value = false
    fetchData()
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '上传失败')
  } finally {
    uploadLoading.value = false
  }
}

const handleDownloadFile = async (file: PaperFile) => {
  try {
    const response = await paperApi.downloadFile(file.id)
    const blob = new Blob([response.data], { type: 'application/pdf' })
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = file.filename
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(url)
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '下载失败')
  }
}

const handleDeleteFile = async (file: PaperFile) => {
  ElMessageBox.confirm('确定要删除这个附件吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await paperApi.deleteFile(file.id)
      ElMessage.success('删除成功')
      if (currentPaper.value && currentPaper.value.files) {
        currentPaper.value.files = currentPaper.value.files.filter(f => f.id !== file.id)
      }
      fetchData()
    } catch (error: any) {
      ElMessage.error(error.response?.data?.detail || '删除失败')
    }
  }).catch(() => {})
}

onMounted(() => {
  fetchData()
  fetchStats()
})
</script>

<style scoped>
.paper-container {
  max-width: 1600px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.page-title {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
}

.header-actions {
  display: flex;
  gap: 10px;
}

.stats-row {
  margin-bottom: 20px;
}

.stats-card {
  border-radius: 12px;
  border: none;
}

.stats-content {
  display: flex;
  align-items: center;
  gap: 15px;
}

.stats-icon {
  width: 50px;
  height: 50px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
}

.total-icon {
  background: linear-gradient(135deg, #409eff, #79bbff);
  color: #fff;
}

.thesis-icon {
  background: linear-gradient(135deg, #e6a23c, #f0c78a);
  color: #fff;
}

.paper-icon {
  background: linear-gradient(135deg, #67c23a, #95d475);
  color: #fff;
}

.draft-icon {
  background: linear-gradient(135deg, #909399, #c0c4cc);
  color: #fff;
}

.submitted-icon {
  background: linear-gradient(135deg, #409eff, #79bbff);
  color: #fff;
}

.published-icon {
  background: linear-gradient(135deg, #67c23a, #95d475);
  color: #fff;
}

.stats-info {
  flex: 1;
}

.stats-value {
  font-size: 22px;
  font-weight: 600;
  color: #303133;
}

.stats-label {
  font-size: 13px;
  color: #909399;
  margin-top: 4px;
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
