<template>
  <div class="paper-container">
    <div class="page-header">
      <div class="header-left">
        <div class="page-icon">
          <el-icon><Notebook /></el-icon>
        </div>
        <div class="header-info">
          <h2 class="page-title">学生论文管理</h2>
          <p class="page-desc">管理毕业论文和发表的小论文信息</p>
        </div>
      </div>
      <div class="header-actions">
        <el-button v-if="canCreatePaper" type="primary" size="large" @click="handleAdd">
          <el-icon><Plus /></el-icon>
          新增论文
        </el-button>
      </div>
    </div>

    <el-row :gutter="20" class="stats-row">
      <el-col :xs="12" :sm="12" :md="8" :lg="4">
        <el-card class="stats-card" shadow="hover">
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
      <el-col :xs="12" :sm="12" :md="8" :lg="4">
        <el-card class="stats-card" shadow="hover">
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
      <el-col :xs="12" :sm="12" :md="8" :lg="4">
        <el-card class="stats-card" shadow="hover">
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
      <el-col :xs="12" :sm="12" :md="8" :lg="4">
        <el-card class="stats-card" shadow="hover">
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
      <el-col :xs="12" :sm="12" :md="8" :lg="4">
        <el-card class="stats-card" shadow="hover">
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
      <el-col :xs="12" :sm="12" :md="8" :lg="4">
        <el-card class="stats-card" shadow="hover">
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

    <el-card class="filter-card" shadow="never">
      <el-form :inline="true" :model="queryParams" class="filter-form">
        <el-form-item label="论文类型">
          <el-select v-model="queryParams.paper_type" placeholder="全部类型" clearable style="width: 140px">
            <el-option label="毕业论文" value="thesis" />
            <el-option label="发表论文" value="paper" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="queryParams.status" placeholder="全部状态" clearable style="width: 120px">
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
            style="width: 240px"
          />
        </el-form-item>
        <el-form-item label="关键词">
          <el-input
            v-model="queryParams.keyword"
            placeholder="标题/作者/关键词"
            clearable
            style="width: 180px"
            @keyup.enter="fetchData"
          />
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

    <el-card class="table-card" shadow="never">
      <el-table
        v-loading="loading"
        :data="paperList"
        stripe
        :row-class-name="getRowClassName"
        @row-click="handleRowClick"
        highlight-current-row
      >
        <el-table-column prop="id" label="ID" width="70" align="center" />
        <el-table-column prop="title" label="论文标题" min-width="220" show-overflow-tooltip>
          <template #default="scope">
            <div class="title-cell">
              <span class="title-text">{{ scope.row.title }}</span>
              <el-tag
                v-if="scope.row.paper_type === 'thesis'"
                type="warning"
                effect="light"
                size="small"
                class="type-tag"
              >
                毕业论文
              </el-tag>
              <el-tag
                v-else
                type="primary"
                effect="light"
                size="small"
                class="type-tag"
              >
                发表论文
              </el-tag>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="authors" label="作者" width="120" show-overflow-tooltip />
        <el-table-column prop="publication" label="发表刊物" width="150" show-overflow-tooltip>
          <template #default="scope">
            <span v-if="scope.row.publication">{{ scope.row.publication }}</span>
            <span v-else class="empty-text">-</span>
          </template>
        </el-table-column>
        <el-table-column prop="publication_date" label="发表日期" width="110" align="center">
          <template #default="scope">
            <span v-if="scope.row.publication_date">{{ scope.row.publication_date }}</span>
            <span v-else class="empty-text">-</span>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100" align="center">
          <template #default="scope">
            <el-tag :type="getStatusType(scope.row.status)" effect="light" size="small">
              {{ getStatusText(scope.row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="files" label="附件" width="80" align="center">
          <template #default="scope">
            <div v-if="scope.row.files && scope.row.files.length > 0" class="file-badge">
              <el-icon color="#409eff"><Document /></el-icon>
              <span class="file-count">{{ scope.row.files.length }}</span>
            </div>
            <span v-else class="empty-text">-</span>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="160">
          <template #default="scope">
            {{ formatDate(scope.row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="280" fixed="right" align="center">
          <template #default="scope">
            <el-button type="primary" link @click.stop="handleView(scope.row)">
              <el-icon><View /></el-icon>
              详情
            </el-button>
            <el-button v-if="canEditPaper" type="primary" link @click.stop="handleEdit(scope.row)">
              <el-icon><Edit /></el-icon>
              编辑
            </el-button>
            <el-button v-if="canEditPaper" type="primary" link @click.stop="handleUploadFile(scope.row)">
              <el-icon><Upload /></el-icon>
              附件
            </el-button>
            <el-button v-if="canDeletePaper" type="danger" link @click.stop="handleDelete(scope.row)">
              <el-icon><Delete /></el-icon>
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-container">
        <el-pagination
          v-model:current-page="queryParams.page"
          v-model:page-size="queryParams.limit"
          :page-sizes="[10, 20, 50]"
          :total="total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="fetchData"
          @current-change="fetchData"
        />
      </div>
    </el-card>

    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑论文' : '新增论文'"
      width="800px"
      :close-on-click-modal="false"
      class="paper-dialog"
    >
      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-width="100px"
        class="paper-form"
      >
        <el-form-item label="论文标题" prop="title">
          <el-input v-model="form.title" placeholder="请输入论文标题" size="large" />
        </el-form-item>

        <el-row :gutter="24">
          <el-col :span="12">
            <el-form-item label="论文类型" prop="paper_type">
              <el-radio-group v-model="form.paper_type" size="large">
                <el-radio value="thesis" border>
                  <el-icon><Reading /></el-icon>
                  毕业论文
                </el-radio>
                <el-radio value="paper" border>
                  <el-icon><Files /></el-icon>
                  发表论文
                </el-radio>
              </el-radio-group>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="状态" prop="status">
              <el-select v-model="form.status" placeholder="请选择状态" style="width: 100%" size="large">
                <el-option label="草稿" value="draft" />
                <el-option label="已提交" value="submitted" />
                <el-option label="已发表" value="published" />
                <el-option label="已拒绝" value="rejected" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="24">
          <el-col :span="12">
            <el-form-item label="作者" prop="authors">
              <el-input v-model="form.authors" placeholder="请输入作者，多个用逗号分隔" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="发表日期">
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

        <el-form-item label="关键词">
          <el-input
            v-model="form.keywords"
            placeholder="请输入关键词，多个用逗号分隔"
          />
        </el-form-item>

        <el-form-item label="摘要">
          <el-input
            v-model="form.abstract"
            type="textarea"
            :rows="4"
            placeholder="请输入论文摘要"
            show-word-limit
            :maxlength="2000"
          />
        </el-form-item>

        <el-divider v-if="form.paper_type === 'paper'">
          <span class="divider-text">
            <el-icon><Files /></el-icon>
            发表论文专用信息
          </span>
        </el-divider>

        <template v-if="form.paper_type === 'paper'">
          <el-row :gutter="24">
            <el-col :span="12">
              <el-form-item label="发表刊物">
                <el-input v-model="form.publication" placeholder="请输入发表刊物" />
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="期刊">
                <el-input v-model="form.journal" placeholder="请输入期刊名称" />
              </el-form-item>
            </el-col>
          </el-row>

          <el-row :gutter="24">
            <el-col :span="8">
              <el-form-item label="卷">
                <el-input v-model="form.volume" placeholder="卷" />
              </el-form-item>
            </el-col>
            <el-col :span="8">
              <el-form-item label="期">
                <el-input v-model="form.issue" placeholder="期" />
              </el-form-item>
            </el-col>
            <el-col :span="8">
              <el-form-item label="页码">
                <el-input v-model="form.pages" placeholder="如：1-10" />
              </el-form-item>
            </el-col>
          </el-row>

          <el-form-item label="DOI">
            <el-input
              v-model="form.doi"
              placeholder="请输入DOI，如：10.1109/TNNLS.2024.1234567"
            >
              <template #prefix>
                <span style="color: #909399; font-size: 13px">https://doi.org/</span>
              </template>
            </el-input>
          </el-form-item>
        </template>

        <template v-else>
          <el-alert
            title="毕业论文无需填写期刊、卷、期、DOI等发表论文专用信息"
            type="info"
            :closable="false"
            show-icon
            style="margin-bottom: 20px"
          />
        </template>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false" size="large">取消</el-button>
          <el-button type="primary" :loading="submitLoading" @click="handleSubmit" size="large">
            确定保存
          </el-button>
        </span>
      </template>
    </el-dialog>

    <el-dialog
      v-model="detailVisible"
      title="论文详情"
      width="950px"
      :close-on-click-modal="false"
      class="detail-dialog"
    >
      <template v-if="currentPaper">
        <div class="detail-header">
          <h3 class="detail-title">{{ currentPaper.title }}</h3>
          <div class="detail-tags">
            <el-tag :type="currentPaper.paper_type === 'thesis' ? 'warning' : 'primary'" size="large">
              {{ currentPaper.paper_type === 'thesis' ? '毕业论文' : '发表论文' }}
            </el-tag>
            <el-tag :type="getStatusType(currentPaper.status)" size="large">
              {{ getStatusText(currentPaper.status) }}
            </el-tag>
          </div>
        </div>

        <el-descriptions :column="3" border class="detail-desc">
          <el-descriptions-item label="作者" :span="2">
            <span class="highlight-text">{{ currentPaper.authors || '-' }}</span>
          </el-descriptions-item>
          <el-descriptions-item label="创建人">
            {{ currentPaper.creator?.name || '-' }}
          </el-descriptions-item>
          <el-descriptions-item label="关键词" :span="2">
            <el-tag
              v-for="(keyword, index) in currentPaper.keywords?.split(',')"
              :key="index"
              size="small"
              style="margin-right: 8px; margin-bottom: 4px"
            >
              {{ keyword.trim() }}
            </el-tag>
            <span v-if="!currentPaper.keywords" class="empty-text">-</span>
          </el-descriptions-item>
          <el-descriptions-item label="创建时间">
            {{ formatDate(currentPaper.created_at) }}
          </el-descriptions-item>
        </el-descriptions>

        <el-divider content-position="left">
          <span class="divider-text">摘要信息</span>
        </el-divider>

        <div class="abstract-section">
          <p v-if="currentPaper.abstract" class="abstract-text">
            {{ currentPaper.abstract }}
          </p>
          <p v-else class="empty-text">暂无摘要</p>
        </div>

        <template v-if="currentPaper.paper_type === 'paper'">
          <el-divider content-position="left">
            <span class="divider-text">
              <el-icon><Files /></el-icon>
              发表信息
            </span>
          </el-divider>

          <el-descriptions :column="3" border>
            <el-descriptions-item label="发表刊物">
              <span class="highlight-text">{{ currentPaper.publication || '-' }}</span>
            </el-descriptions-item>
            <el-descriptions-item label="期刊">
              <span class="highlight-text">{{ currentPaper.journal || '-' }}</span>
            </el-descriptions-item>
            <el-descriptions-item label="发表日期">
              {{ currentPaper.publication_date || '-' }}
            </el-descriptions-item>
            <el-descriptions-item label="卷/期/页码">
              {{ [currentPaper.volume, currentPaper.issue, currentPaper.pages].filter(Boolean).join('/') || '-' }}
            </el-descriptions-item>
            <el-descriptions-item label="DOI" :span="2">
              <el-link
                v-if="currentPaper.doi"
                type="primary"
                :href="'https://doi.org/' + currentPaper.doi"
                target="_blank"
              >
                <el-icon><Link /></el-icon>
                https://doi.org/{{ currentPaper.doi }}
              </el-link>
              <span v-else class="empty-text">-</span>
            </el-descriptions-item>
          </el-descriptions>
        </template>

        <el-divider content-position="left">
          <span class="divider-text">
            <el-icon><Document /></el-icon>
            附件列表
          </span>
        </el-divider>

        <div v-if="currentPaper.files && currentPaper.files.length > 0" class="file-list">
          <div v-for="file in currentPaper.files" :key="file.id" class="file-item">
            <div class="file-info">
              <div class="file-icon-box">
                <el-icon class="file-icon"><Document /></el-icon>
              </div>
              <div class="file-detail">
                <div class="file-name">{{ file.filename }}</div>
                <div class="file-meta">
                  <span>{{ formatFileSize(file.file_size) }}</span>
                  <span class="meta-separator">|</span>
                  <span>上传时间：{{ formatDate(file.created_at) }}</span>
                  <span v-if="file.description" class="meta-separator">|</span>
                  <span v-if="file.description">描述：{{ file.description }}</span>
                </div>
              </div>
            </div>
            <div class="file-actions">
              <el-button type="primary" link @click="handleDownloadFile(file)">
                <el-icon><Download /></el-icon>
                下载
              </el-button>
              <el-button v-if="canDeletePaper" type="danger" link @click="handleDeleteFile(file)">
                <el-icon><Delete /></el-icon>
                删除
              </el-button>
            </div>
          </div>
        </div>
        <el-empty v-else description="暂无附件" :image-size="60" />
      </template>

      <template #footer>
        <span class="dialog-footer">
          <el-button @click="detailVisible = false" size="large">关闭</el-button>
          <el-button v-if="canEditPaper" type="primary" @click="handleEditFromDetail" size="large">
            <el-icon><Edit /></el-icon>
            编辑论文
          </el-button>
        </span>
      </template>
    </el-dialog>

    <el-dialog
      v-model="uploadDialogVisible"
      title="上传PDF附件"
      width="550px"
      :close-on-click-modal="false"
      class="upload-dialog"
    >
      <div class="upload-content">
        <el-upload
          ref="uploadRef"
          :auto-upload="false"
          :limit="1"
          accept=".pdf"
          :on-change="handleFileChange"
          :on-exceed="handleFileExceed"
          drag
          class="upload-dragger"
        >
          <el-icon class="el-icon--upload" :size="48"><UploadFilled /></el-icon>
          <div class="el-upload__text">
            将PDF文件拖到此处，或<em>点击上传</em>
          </div>
          <template #tip>
            <div class="el-upload__tip">
              <el-icon><InfoFilled /></el-icon>
              只能上传PDF文件，单文件不超过50MB
            </div>
          </template>
        </el-upload>

        <div v-if="selectedFile" class="selected-file-info">
          <el-alert
            :title="'已选择文件：' + selectedFile.name"
            type="success"
            :closable="false"
            show-icon
          >
            <template #default>
              文件大小：{{ formatFileSize(selectedFile.size || 0) }}
            </template>
          </el-alert>
        </div>

        <el-form style="margin-top: 20px;">
          <el-form-item label="文件描述">
            <el-input
              v-model="uploadDescription"
              type="textarea"
              :rows="2"
              placeholder="请输入文件描述（可选，如：论文正文、补充材料等）"
              maxlength="200"
              show-word-limit
            />
          </el-form-item>
        </el-form>
      </div>

      <template #footer>
        <span class="dialog-footer">
          <el-button @click="uploadDialogVisible = false" size="large">取消</el-button>
          <el-button
            type="primary"
            :loading="uploadLoading"
            :disabled="!selectedFile"
            @click="handleUploadSubmit"
            size="large"
          >
            <el-icon><Upload /></el-icon>
            确认上传
          </el-button>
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
  UploadFilled, Notebook, View, Edit, Delete, Download, Link,
  InfoFilled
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
  title: [
    { required: true, message: '请输入论文标题', trigger: 'blur' },
    { min: 2, max: 500, message: '标题长度在 2 到 500 个字符', trigger: 'blur' }
  ],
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

const getRowClassName = ({ rowIndex }: { rowIndex: number }) => {
  return rowIndex % 2 === 0 ? 'row-even' : 'row-odd'
}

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

const handleRowClick = (row: Paper) => {
  // 点击行不做任何事，由操作按钮控制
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

const handleEditFromDetail = () => {
  if (currentPaper.value) {
    detailVisible.value = false
    handleEdit(currentPaper.value)
  }
}

const handleDelete = (row: Paper) => {
  ElMessageBox.confirm(`确定要删除论文"${row.title}"吗？`, '确认删除', {
    confirmButtonText: '确定删除',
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
  ElMessage.warning('只能上传一个文件，请先删除已选择的文件')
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
  ElMessageBox.confirm(`确定要删除附件"${file.filename}"吗？`, '确认删除', {
    confirmButtonText: '确定删除',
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
  margin-bottom: 24px;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 16px;
}

.page-icon {
  width: 48px;
  height: 48px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-size: 24px;
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
}

.header-info {
  display: flex;
  flex-direction: column;
}

.page-title {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
  color: #303133;
}

.page-desc {
  margin: 4px 0 0;
  font-size: 13px;
  color: #909399;
}

.header-actions {
  display: flex;
  gap: 10px;
}

.stats-row {
  margin-bottom: 24px;
}

.stats-card {
  border-radius: 12px;
  border: none;
  transition: all 0.3s ease;
}

.stats-card:hover {
  transform: translateY(-4px);
}

.stats-content {
  display: flex;
  align-items: center;
  gap: 16px;
}

.stats-icon {
  width: 56px;
  height: 56px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 28px;
}

.total-icon {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
}

.thesis-icon {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
  color: #fff;
}

.paper-icon {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
  color: #fff;
}

.draft-icon {
  background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
  color: #fff;
}

.submitted-icon {
  background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);
  color: #fff;
}

.published-icon {
  background: linear-gradient(135deg, #a8edea 0%, #fed6e3 100%);
  color: #333;
}

.stats-info {
  flex: 1;
}

.stats-value {
  font-size: 26px;
  font-weight: 700;
  color: #303133;
  line-height: 1.2;
}

.stats-label {
  font-size: 13px;
  color: #909399;
  margin-top: 6px;
}

.filter-card {
  margin-bottom: 20px;
  border-radius: 12px;
  border: none;
}

.filter-form {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 16px;
}

.table-card {
  border-radius: 12px;
  border: none;
}

.title-cell {
  display: flex;
  align-items: center;
  gap: 8px;
}

.title-text {
  font-weight: 500;
}

.type-tag {
  margin-left: 8px;
}

.empty-text {
  color: #c0c4cc;
}

.file-badge {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 4px;
  background: #ecf5ff;
  border-radius: 12px;
  padding: 4px 10px;
}

.file-count {
  font-size: 12px;
  font-weight: 600;
  color: #409eff;
}

.pagination-container {
  display: flex;
  justify-content: flex-end;
  padding-top: 24px;
}

.paper-form :deep(.el-divider__text) {
  color: #667eea;
  font-weight: 600;
}

.divider-text {
  display: flex;
  align-items: center;
  gap: 6px;
}

.detail-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 20px;
  padding-bottom: 16px;
  border-bottom: 1px solid #ebeef5;
}

.detail-title {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
  color: #303133;
  flex: 1;
  padding-right: 20px;
}

.detail-tags {
  display: flex;
  gap: 10px;
}

.detail-desc {
  margin-bottom: 16px;
}

.highlight-text {
  font-weight: 500;
  color: #303133;
}

.abstract-section {
  background: #f5f7fa;
  border-radius: 8px;
  padding: 16px 20px;
  margin-bottom: 20px;
}

.abstract-text {
  margin: 0;
  line-height: 1.8;
  color: #606266;
  text-indent: 2em;
}

.file-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.file-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: #f5f7fa;
  border-radius: 8px;
  padding: 16px 20px;
  transition: all 0.3s ease;
}

.file-item:hover {
  background: #ecf5ff;
}

.file-info {
  display: flex;
  align-items: center;
  gap: 16px;
  flex: 1;
}

.file-icon-box {
  width: 48px;
  height: 48px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.file-icon {
  font-size: 24px;
  color: #fff;
}

.file-detail {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.file-name {
  font-size: 14px;
  font-weight: 600;
  color: #303133;
}

.file-meta {
  font-size: 12px;
  color: #909399;
}

.meta-separator {
  margin: 0 8px;
}

.file-actions {
  display: flex;
  gap: 8px;
}

.upload-dragger {
  width: 100%;
}

.upload-dragger :deep(.el-upload-dragger) {
  border-radius: 12px;
  padding: 40px 20px;
}

.selected-file-info {
  margin-top: 16px;
}

:deep(.el-dialog__body) {
  padding: 20px 24px;
}

:deep(.el-dialog__footer) {
  padding: 16px 24px;
  border-top: 1px solid #ebeef5;
}

:deep(.el-radio-button__inner) {
  padding: 12px 20px;
}

:deep(.el-tag.el-tag--light) {
  border: none;
  padding: 6px 12px;
}
</style>
