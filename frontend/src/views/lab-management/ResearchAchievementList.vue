<template>
  <div class="achievement-list-container">
    <div class="page-header">
      <h2 class="page-title">研究成果管理</h2>
      <el-button type="primary" @click="handleAdd">
        <el-icon><Plus /></el-icon>
        新增成果
      </el-button>
    </div>

    <el-card class="filter-card">
      <el-form :inline="true" :model="queryParams">
        <el-form-item label="类型">
          <el-select v-model="queryParams.type" placeholder="请选择类型" clearable>
            <el-option label="论文" value="paper" />
            <el-option label="专利" value="patent" />
            <el-option label="项目" value="project" />
            <el-option label="获奖" value="award" />
            <el-option label="软件" value="software" />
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
        :data="achievementList"
        stripe
        style="width: 100%"
      >
        <el-table-column prop="id" label="ID" width="80" align="center" />
        <el-table-column prop="type" label="类型" width="100" align="center">
          <template #default="scope">
            <el-tag :type="getAchievementTagType(scope.row.type)" size="small">
              {{ getAchievementTypeText(scope.row.type) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="title" label="成果名称" min-width="250" show-overflow-tooltip />
        <el-table-column prop="authors" label="作者" width="180" show-overflow-tooltip />
        <el-table-column prop="citations" label="引用次数" width="100" align="center">
          <template #default="scope">
            <span v-if="scope.row.citations">
              <el-icon><Document /></el-icon>
              {{ scope.row.citations }}
            </span>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column prop="publication" label="发表/授权" width="150" show-overflow-tooltip />
        <el-table-column prop="publication_date" label="日期" width="120" align="center" />
        <el-table-column label="操作" width="220" fixed="right" align="center">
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
      :title="isEdit ? '编辑研究成果' : '新增研究成果'"
      width="850px"
      :close-on-click-modal="false"
    >
      <el-scrollbar max-height="550px">
        <el-form
          ref="formRef"
          :model="form"
          :rules="rules"
          label-width="120px"
        >
          <el-form-item label="成果类型" prop="type">
            <el-select v-model="form.type" placeholder="请选择成果类型" style="width: 100%">
              <el-option label="论文" value="paper" />
              <el-option label="专利" value="patent" />
              <el-option label="项目" value="project" />
              <el-option label="获奖" value="award" />
              <el-option label="软件" value="software" />
            </el-select>
          </el-form-item>
          
          <el-form-item label="成果名称" prop="title">
            <el-input v-model="form.title" placeholder="请输入成果名称" />
          </el-form-item>
          
          <el-form-item label="作者" prop="authors">
            <el-input v-model="form.authors" placeholder="请输入作者，用逗号分隔" />
          </el-form-item>
          
          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="发表/授权" prop="publication">
                <el-input v-model="form.publication" placeholder="如：NeurIPS 2023" />
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="日期" prop="publication_date">
                <el-date-picker
                  v-model="form.publication_date"
                  type="date"
                  placeholder="选择日期"
                  value-format="YYYY-MM-DD"
                  style="width: 100%"
                />
              </el-form-item>
            </el-col>
          </el-row>
          
          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="期刊/会议" prop="journal">
                <el-input v-model="form.journal" placeholder="请输入期刊或会议名称" />
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="卷期" prop="volume">
                <el-input v-model="form.volume" placeholder="如：第36卷" />
              </el-form-item>
            </el-col>
          </el-row>
          
          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="页码" prop="pages">
                <el-input v-model="form.pages" placeholder="如：12345-12358" />
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="DOI" prop="doi">
                <el-input v-model="form.doi" placeholder="请输入DOI或专利号" />
              </el-form-item>
            </el-col>
          </el-row>

          <el-divider content-position="left">学术引用</el-divider>
          
          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="谷歌学术链接">
                <el-input v-model="form.google_scholar_url" placeholder="粘贴谷歌学术论文链接" />
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="引用次数">
                <el-input-number v-model="form.citations" :min="0" style="width: 100%" placeholder="谷歌学术引用数" />
              </el-form-item>
            </el-col>
          </el-row>
          
          <el-form-item label="原文链接" prop="link_url">
            <el-input v-model="form.link_url" placeholder="论文/项目的官方链接" />
          </el-form-item>
          
          <el-row :gutter="20" v-if="form.type === 'project'">
            <el-col :span="12">
              <el-form-item label="项目编号" prop="project_number">
                <el-input v-model="form.project_number" placeholder="请输入项目编号" />
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="资助金额(万)" prop="funding_amount">
                <el-input-number v-model="form.funding_amount" :min="0" :precision="2" style="width: 100%" />
              </el-form-item>
            </el-col>
          </el-row>
          
          <el-form-item label="资助来源" prop="funding_source" v-if="form.type === 'project'">
            <el-input v-model="form.funding_source" placeholder="如：国家自然科学基金" />
          </el-form-item>
          
          <el-form-item label="关键词" prop="keywords">
            <el-input
              v-model="form.keywords"
              type="textarea"
              :rows="2"
              placeholder="请输入关键词，用逗号分隔"
            />
          </el-form-item>
          
          <el-form-item label="摘要" prop="abstract">
            <el-input
              v-model="form.abstract"
              type="textarea"
              :rows="4"
              placeholder="请输入摘要"
            />
          </el-form-item>
          
          <el-form-item label="排序" prop="sort_order">
            <el-input-number v-model="form.sort_order" :min="0" :max="999" />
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
      title="研究成果详情"
      width="750px"
    >
      <div v-if="selectedAchievement" class="achievement-detail">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="成果类型">
            <el-tag :type="getAchievementTagType(selectedAchievement.type)" size="small">
              {{ getAchievementTypeText(selectedAchievement.type) }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="发表日期">{{ selectedAchievement.publication_date || '-' }}</el-descriptions-item>
          <el-descriptions-item label="成果名称" :span="2">{{ selectedAchievement.title }}</el-descriptions-item>
          <el-descriptions-item label="作者" :span="2">{{ selectedAchievement.authors || '-' }}</el-descriptions-item>
          <el-descriptions-item label="发表/授权">{{ selectedAchievement.publication || '-' }}</el-descriptions-item>
          <el-descriptions-item label="期刊">{{ selectedAchievement.journal || '-' }}</el-descriptions-item>
          <el-descriptions-item label="卷期">{{ selectedAchievement.volume || '-' }}</el-descriptions-item>
          <el-descriptions-item label="页码">{{ selectedAchievement.pages || '-' }}</el-descriptions-item>
          <el-descriptions-item label="引用次数">
            <span v-if="selectedAchievement.citations">
              <el-icon><Document /></el-icon>
              {{ selectedAchievement.citations }} 次
            </span>
            <span v-else>-</span>
          </el-descriptions-item>
          <el-descriptions-item label="DOI/编号" :span="2">{{ selectedAchievement.doi || '-' }}</el-descriptions-item>
          <template v-if="selectedAchievement.google_scholar_url">
            <el-descriptions-item label="谷歌学术链接" :span="2">
              <el-link :href="selectedAchievement.google_scholar_url" target="_blank" type="primary">
                <el-icon><Link /></el-icon>
                {{ selectedAchievement.google_scholar_url }}
              </el-link>
            </el-descriptions-item>
          </template>
          <template v-if="selectedAchievement.link_url">
            <el-descriptions-item label="原文链接" :span="2">
              <el-link :href="selectedAchievement.link_url" target="_blank" type="primary">
                <el-icon><Link /></el-icon>
                {{ selectedAchievement.link_url }}
              </el-link>
            </el-descriptions-item>
          </template>
          <template v-if="selectedAchievement.type === 'project'">
            <el-descriptions-item label="项目编号">{{ selectedAchievement.project_number || '-' }}</el-descriptions-item>
            <el-descriptions-item label="资助金额">{{ selectedAchievement.funding_amount ? selectedAchievement.funding_amount + '万元' : '-' }}</el-descriptions-item>
            <el-descriptions-item label="资助来源" :span="2">{{ selectedAchievement.funding_source || '-' }}</el-descriptions-item>
          </template>
        </el-descriptions>
        
        <el-divider content-position="left">关键词</el-divider>
        <div class="detail-content">
          <el-tag v-for="(keyword, index) in getKeywords(selectedAchievement.keywords)" :key="index" class="keyword-tag">
            {{ keyword.trim() }}
          </el-tag>
        </div>
        
        <el-divider content-position="left">摘要</el-divider>
        <div class="detail-content">
          {{ selectedAchievement.abstract || '暂无' }}
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox, type FormInstance, type FormRules } from 'element-plus'
import { Plus, Search, Refresh, Document, Link } from '@element-plus/icons-vue'
import { researchAchievementApi } from '../../api'
import type { ResearchAchievement } from '../../types'

const loading = ref(false)
const submitLoading = ref(false)
const dialogVisible = ref(false)
const viewDialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref<FormInstance>()
const achievementList = ref<ResearchAchievement[]>([])
const total = ref(0)
const editId = ref<number | null>(null)
const selectedAchievement = ref<ResearchAchievement | null>(null)

const queryParams = reactive({
  page: 1,
  limit: 10,
  type: ''
})

const form = reactive({
  type: 'paper',
  title: '',
  authors: '',
  publication: '',
  publication_date: '',
  journal: '',
  volume: '',
  pages: '',
  doi: '',
  project_number: '',
  funding_amount: 0,
  funding_source: '',
  keywords: '',
  abstract: '',
  link_url: '',
  google_scholar_url: '',
  citations: 0,
  sort_order: 0
})

const rules: FormRules = {
  type: [{ required: true, message: '请选择成果类型', trigger: 'change' }],
  title: [{ required: true, message: '请输入成果名称', trigger: 'blur' }]
}

const getAchievementTypeText = (type: string) => {
  const map: Record<string, string> = {
    paper: '论文',
    patent: '专利',
    project: '项目',
    award: '获奖',
    software: '软件'
  }
  return map[type] || type
}

const getAchievementTagType = (type: string) => {
  const map: Record<string, string> = {
    paper: 'primary',
    patent: 'success',
    project: 'warning',
    award: 'danger',
    software: 'info'
  }
  return map[type] || 'info'
}

const getKeywords = (keywords?: string) => {
  if (!keywords) return []
  return keywords.split(',').filter(k => k.trim())
}

const fetchData = async () => {
  loading.value = true
  try {
    const params: any = {
      skip: (queryParams.page - 1) * queryParams.limit,
      limit: queryParams.limit
    }
    if (queryParams.type) params.type = queryParams.type
    
    const response = await researchAchievementApi.getAchievements(params)
    achievementList.value = response.data || []
    total.value = achievementList.value.length
  } catch {
    ElMessage.error('获取研究成果列表失败')
    achievementList.value = []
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
  queryParams.type = ''
  handleSearch()
}

const resetForm = () => {
  Object.assign(form, {
    type: 'paper',
    title: '',
    authors: '',
    publication: '',
    publication_date: '',
    journal: '',
    volume: '',
    pages: '',
    doi: '',
    project_number: '',
    funding_amount: 0,
    funding_source: '',
    keywords: '',
    abstract: '',
    link_url: '',
    google_scholar_url: '',
    citations: 0,
    sort_order: 0
  })
}

const handleAdd = () => {
  isEdit.value = false
  editId.value = null
  resetForm()
  dialogVisible.value = true
}

const handleView = (row: ResearchAchievement) => {
  selectedAchievement.value = row
  viewDialogVisible.value = true
}

const handleEdit = (row: ResearchAchievement) => {
  isEdit.value = true
  editId.value = row.id
  Object.assign(form, {
    type: row.type || 'paper',
    title: row.title,
    authors: row.authors || '',
    publication: row.publication || '',
    publication_date: row.publication_date || '',
    journal: row.journal || '',
    volume: row.volume || '',
    pages: row.pages || '',
    doi: row.doi || '',
    project_number: row.project_number || '',
    funding_amount: row.funding_amount || 0,
    funding_source: row.funding_source || '',
    keywords: row.keywords || '',
    abstract: row.abstract || '',
    link_url: row.link_url || '',
    google_scholar_url: row.google_scholar_url || '',
    citations: row.citations || 0,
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
          type: form.type,
          title: form.title,
          sort_order: form.sort_order
        }
        
        if (form.authors) submitData.authors = form.authors
        if (form.publication) submitData.publication = form.publication
        if (form.publication_date) submitData.publication_date = form.publication_date
        if (form.journal) submitData.journal = form.journal
        if (form.volume) submitData.volume = form.volume
        if (form.pages) submitData.pages = form.pages
        if (form.doi) submitData.doi = form.doi
        if (form.project_number) submitData.project_number = form.project_number
        if (form.funding_amount !== undefined && form.funding_amount !== null) submitData.funding_amount = form.funding_amount
        if (form.funding_source) submitData.funding_source = form.funding_source
        if (form.keywords) submitData.keywords = form.keywords
        if (form.abstract) submitData.abstract = form.abstract
        if (form.link_url) submitData.link_url = form.link_url
        if (form.google_scholar_url) submitData.google_scholar_url = form.google_scholar_url
        if (form.citations !== undefined && form.citations !== null) submitData.citations = form.citations
        
        if (isEdit.value && editId.value) {
          await researchAchievementApi.updateAchievement(editId.value, submitData)
          ElMessage.success('更新成功')
        } else {
          await researchAchievementApi.createAchievement(submitData)
          ElMessage.success('创建成功')
        }
        dialogVisible.value = false
        fetchData()
      } catch (error: any) {
        console.error('提交失败:', error)
        const errorMsg = error.response?.data?.detail || error.message || '操作失败'
        ElMessage.error(errorMsg)
      } finally {
        submitLoading.value = false
      }
    }
  })
}

const handleDelete = (row: ResearchAchievement) => {
  ElMessageBox.confirm(`确定要删除研究成果 "${row.title}" 吗？`, '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await researchAchievementApi.deleteAchievement(row.id)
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
.achievement-list-container {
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

.achievement-detail {
  line-height: 1.8;
}

.detail-content {
  color: #606266;
  font-size: 14px;
  white-space: pre-wrap;
}

.keyword-tag {
  margin-right: 8px;
  margin-bottom: 4px;
}
</style>
