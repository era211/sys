<template>
  <div class="notification-container">
    <div class="page-header">
      <h2 class="page-title">通知公告</h2>
      <el-space>
        <el-button 
          v-if="canManageNotifications" 
          type="primary" 
          @click="handleAddNotification"
        >
          <el-icon><Plus /></el-icon>
          发布通知
        </el-button>
        <el-button 
          v-if="canManageNotifications" 
          type="warning" 
          @click="handleTriggerCrawl"
          :loading="crawlLoading"
        >
          <el-icon><Refresh /></el-icon>
          同步会议DDL
        </el-button>
      </el-space>
    </div>

    <el-card class="filter-card">
      <el-form :inline="true" :model="filterForm" class="filter-form">
        <el-form-item label="通知类型">
          <el-select 
            v-model="filterForm.type" 
            placeholder="全部类型" 
            clearable
            @change="handleFilterChange"
          >
            <el-option label="日常事务" value="general" />
            <el-option label="卫生打扫" value="cleaning" />
            <el-option label="会议DDL" value="conference_ddl" />
            <el-option label="一般信息" value="info" />
            <el-option label="重要提醒" value="warning" />
            <el-option label="成功通知" value="success" />
            <el-option label="错误提示" value="error" />
          </el-select>
        </el-form-item>
        <el-form-item label="来源">
          <el-select 
            v-model="filterForm.source" 
            placeholder="全部来源" 
            clearable
            @change="handleFilterChange"
          >
            <el-option label="手动发布" value="manual" />
            <el-option label="自动获取" value="auto" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select 
            v-model="filterForm.is_read" 
            placeholder="全部状态" 
            clearable
            @change="handleFilterChange"
          >
            <el-option label="未读" :value="false" />
            <el-option label="已读" :value="true" />
          </el-select>
        </el-form-item>
        <el-form-item label="排序">
          <el-select 
            v-model="filterForm.sort_by" 
            @change="handleFilterChange"
          >
            <el-option label="创建时间" value="created_at" />
            <el-option label="优先级" value="priority" />
            <el-option label="过期时间" value="expires_at" />
          </el-select>
        </el-form-item>
        <el-form-item label="排序方式">
          <el-radio-group v-model="filterForm.sort_order" @change="handleFilterChange">
            <el-radio-button value="desc">降序</el-radio-button>
            <el-radio-button value="asc">升序</el-radio-button>
          </el-radio-group>
        </el-form-item>
        <el-form-item>
          <el-input 
            v-model="filterForm.keyword" 
            placeholder="搜索标题或内容" 
            clearable
            style="width: 200px"
            @keyup.enter="handleSearch"
            @clear="handleSearch"
          >
            <template #prefix>
              <el-icon><Search /></el-icon>
            </template>
          </el-input>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">
            <el-icon><Search /></el-icon>
            搜索
          </el-button>
          <el-button @click="handleResetFilter">
            重置
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card class="action-card">
      <el-space>
        <el-button type="primary" link @click="handleMarkAllRead">
          <el-icon><Checked /></el-icon>
          全部已读
        </el-button>
        <el-badge :value="notificationStore.unreadCount" class="item">
          <span>未读: {{ notificationStore.unreadCount }}</span>
        </el-badge>
        <el-divider direction="vertical" />
        <el-tabs v-model="activeTab" type="card" @tab-change="handleTabChange">
          <el-tab-pane label="全部通知" name="all" />
          <el-tab-pane label="会议DDL" name="conference" />
        </el-tabs>
      </el-space>
    </el-card>

    <div v-if="activeTab === 'all'">
      <el-timeline>
        <el-timeline-item
          v-for="notification in notificationList"
          :key="notification.id"
          :type="getNotificationType(notification.type)"
          :timestamp="formatTime(notification.created_at)"
          placement="top"
        >
          <el-card
            class="notification-card"
            :class="{ 'is-read': notification.is_read, 'is-high-priority': notification.priority >= 3 }"
            shadow="hover"
            @click="handleViewNotification(notification)"
          >
            <div class="notification-header">
              <div class="notification-title">
                <el-icon v-if="!notification.is_read" class="unread-dot"><Circle /></el-icon>
                <el-tag v-if="notification.priority >= 3" type="danger" size="small" effect="dark">
                  紧急
                </el-tag>
                <el-tag v-if="notification.source === 'auto'" type="info" size="small">
                  自动
                </el-tag>
                <span>{{ notification.title }}</span>
              </div>
              <div class="notification-actions" @click.stop>
                <el-tag :type="getNotificationType(notification.type)" size="small">
                  {{ getNotificationTypeText(notification.type) }}
                </el-tag>
                <el-button 
                  v-if="canManageNotifications && notification.source !== 'auto'"
                  type="primary" 
                  link 
                  size="small"
                  @click="handleEditNotification(notification)"
                >
                  编辑
                </el-button>
                <el-button 
                  v-if="canManageNotifications"
                  type="danger" 
                  link 
                  size="small"
                  @click="handleDeleteNotification(notification)"
                >
                  删除
                </el-button>
              </div>
            </div>
            <p class="notification-content" v-if="notification.content">
              {{ truncateContent(notification.content) }}
            </p>
            <div class="notification-meta" v-if="notification.conference_ddl">
              <el-divider />
              <div class="conference-info">
                <div class="conference-header">
                  <el-tag :type="getConferenceLevelType(notification.conference_ddl.level)" size="small">
                    {{ notification.conference_ddl.level }}类会议
                  </el-tag>
                  <span class="conference-name">{{ notification.conference_ddl.conference_name }}</span>
                </div>
                <div class="conference-details">
                  <div class="detail-item">
                    <el-icon><Timer /></el-icon>
                    <span>截止时间: {{ formatDateTime(notification.conference_ddl.deadline_date) }}</span>
                    <el-tag v-if="isDeadlineUrgent(notification.conference_ddl.deadline_date)" type="danger" size="small">
                      {{ getDaysRemaining(notification.conference_ddl.deadline_date) }}
                    </el-tag>
                  </div>
                  <div class="detail-item" v-if="notification.conference_ddl.conference_date">
                    <el-icon><Calendar /></el-icon>
                    <span>会议日期: {{ formatDate(notification.conference_ddl.conference_date) }}</span>
                  </div>
                  <div class="detail-item" v-if="notification.conference_ddl.location">
                    <el-icon><Location /></el-icon>
                    <span>会议地点: {{ notification.conference_ddl.location }}</span>
                  </div>
                  <div class="detail-item" v-if="notification.conference_ddl.link_url">
                    <el-icon><Link /></el-icon>
                    <a :href="notification.conference_ddl.link_url" target="_blank" class="conference-link">
                      查看详情
                    </a>
                  </div>
                </div>
              </div>
            </div>
          </el-card>
        </el-timeline-item>
      </el-timeline>
    </div>

    <div v-else>
      <el-table :data="conferenceDDLList" style="width: 100%" v-loading="loading">
        <el-table-column prop="conference_name" label="会议名称" min-width="200">
          <template #default="scope">
            <div class="conference-name-cell">
              <el-tag :type="getConferenceLevelType(scope.row.level)" size="small">
                {{ scope.row.level }}类
              </el-tag>
              <span>{{ scope.row.conference_name }}</span>
              <span class="conference-name-en" v-if="scope.row.conference_name_en">
                ({{ scope.row.conference_name_en }})
              </span>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="deadline_date" label="投稿截止" width="180">
          <template #default="scope">
            <div class="deadline-cell">
              <span :class="{ 'urgent': isDeadlineUrgent(scope.row.deadline_date) }">
                {{ formatDateTime(scope.row.deadline_date) }}
              </span>
              <el-tag 
                v-if="!scope.row.is_expired && isDeadlineUrgent(scope.row.deadline_date)" 
                type="danger" 
                size="small"
              >
                {{ getDaysRemaining(scope.row.deadline_date) }}
              </el-tag>
              <el-tag v-else-if="scope.row.is_expired" type="info" size="small">
                已过期
              </el-tag>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="conference_date" label="会议日期" width="120">
          <template #default="scope">
            {{ formatDate(scope.row.conference_date) }}
          </template>
        </el-table-column>
        <el-table-column prop="location" label="会议地点" width="150" show-overflow-tooltip />
        <el-table-column prop="source_name" label="数据来源" width="120" />
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="scope">
            <el-button 
              v-if="scope.row.link_url"
              type="primary" 
              link 
              size="small"
              @click="window.open(scope.row.link_url, '_blank')"
            >
              官网
            </el-button>
            <el-button 
              v-if="canManageNotifications"
              type="danger" 
              link 
              size="small"
              @click="handleDeleteConferenceDDL(scope.row)"
            >
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>
    
    <el-empty v-if="activeTab === 'all' && notificationList.length === 0" description="暂无通知" />
    <el-empty v-else-if="activeTab === 'conference' && conferenceDDLList.length === 0" description="暂无会议DDL信息" />
    
    <div class="pagination-container">
      <el-pagination
        v-model:current-page="queryParams.page"
        v-model:page-size="queryParams.limit"
        :page-sizes="[10, 20, 50, 100]"
        :total="total"
        layout="total, sizes, prev, pager, next"
        @size-change="fetchData"
        @current-change="fetchData"
      />
    </div>

    <el-dialog 
      v-model="dialogVisible" 
      :title="dialogMode === 'create' ? '发布通知' : '编辑通知'" 
      width="600px"
    >
      <el-form 
        ref="formRef" 
        :model="notificationForm" 
        :rules="formRules" 
        label-width="100px"
      >
        <el-form-item label="标题" prop="title">
          <el-input v-model="notificationForm.title" placeholder="请输入通知标题" />
        </el-form-item>
        <el-form-item label="类型" prop="type">
          <el-select v-model="notificationForm.type" placeholder="请选择类型" style="width: 100%">
            <el-option label="日常事务通知" value="general" />
            <el-option label="实验室卫生打扫通知" value="cleaning" />
            <el-option label="一般信息" value="info" />
            <el-option label="重要提醒" value="warning" />
            <el-option label="成功通知" value="success" />
            <el-option label="错误提示" value="error" />
          </el-select>
        </el-form-item>
        <el-form-item label="优先级">
          <el-rate v-model="notificationForm.priority" :max="5" show-text />
        </el-form-item>
        <el-form-item label="过期时间">
          <el-date-picker
            v-model="notificationForm.expires_at"
            type="datetime"
            placeholder="选择过期时间（可选）"
            style="width: 100%"
            :disabled-date="disabledDate"
          />
        </el-form-item>
        <el-form-item label="内容" prop="content">
          <el-input 
            v-model="notificationForm.content" 
            type="textarea" 
            :rows="6" 
            placeholder="请输入通知内容" 
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" :loading="submitLoading" @click="handleSubmitNotification">
            {{ dialogMode === 'create' ? '发布' : '保存' }}
          </el-button>
        </span>
      </template>
    </el-dialog>

    <el-dialog 
      v-model="detailDialogVisible" 
      title="通知详情" 
      width="600px"
    >
      <div v-if="currentNotification" class="notification-detail">
        <div class="detail-header">
          <h3>{{ currentNotification.title }}</h3>
          <div class="detail-meta">
            <el-tag :type="getNotificationType(currentNotification.type)" size="small">
              {{ getNotificationTypeText(currentNotification.type) }}
            </el-tag>
            <el-tag v-if="currentNotification.priority >= 3" type="danger" size="small">
              优先级: {{ currentNotification.priority }}
            </el-tag>
            <span class="meta-text">创建时间: {{ formatTime(currentNotification.created_at) }}</span>
            <span class="meta-text" v-if="currentNotification.expires_at">
              过期时间: {{ formatTime(currentNotification.expires_at) }}
            </span>
          </div>
        </div>
        <el-divider />
        <div class="detail-content" v-if="currentNotification.content">
          <p>{{ currentNotification.content }}</p>
        </div>
        <div class="detail-conference" v-if="currentNotification.conference_ddl">
          <el-divider />
          <h4>会议信息</h4>
          <el-descriptions :column="1" border>
            <el-descriptions-item label="会议名称">
              {{ currentNotification.conference_ddl.conference_name }}
              <span v-if="currentNotification.conference_ddl.conference_name_en">
                ({{ currentNotification.conference_ddl.conference_name_en }})
              </span>
            </el-descriptions-item>
            <el-descriptions-item label="会议级别">
              <el-tag :type="getConferenceLevelType(currentNotification.conference_ddl.level)">
                {{ currentNotification.conference_ddl.level }}类会议
              </el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="投稿截止">
              <span :class="{ 'urgent': isDeadlineUrgent(currentNotification.conference_ddl.deadline_date) }">
                {{ formatDateTime(currentNotification.conference_ddl.deadline_date) }}
              </span>
              <el-tag 
                v-if="!currentNotification.conference_ddl.is_expired && isDeadlineUrgent(currentNotification.conference_ddl.deadline_date)" 
                type="danger" 
                size="small"
                style="margin-left: 10px"
              >
                {{ getDaysRemaining(currentNotification.conference_ddl.deadline_date) }}
              </el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="会议日期" v-if="currentNotification.conference_ddl.conference_date">
              {{ formatDate(currentNotification.conference_ddl.conference_date) }}
            </el-descriptions-item>
            <el-descriptions-item label="会议地点" v-if="currentNotification.conference_ddl.location">
              {{ currentNotification.conference_ddl.location }}
            </el-descriptions-item>
            <el-descriptions-item label="会议链接" v-if="currentNotification.conference_ddl.link_url">
              <a :href="currentNotification.conference_ddl.link_url" target="_blank" class="conference-link">
                {{ currentNotification.conference_ddl.link_url }}
              </a>
            </el-descriptions-item>
          </el-descriptions>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox, type FormInstance, type FormRules } from 'element-plus'
import { 
  Plus, Checked, Circle, Search, Refresh, 
  Timer, Calendar, Location, Link 
} from '@element-plus/icons-vue'
import { useUserStore, useNotificationStore } from '../../stores'
import { notificationApi } from '../../api'
import type { 
  Notification, 
  NotificationWithConferenceDDL, 
  ConferenceDDL 
} from '../../types'

const userStore = useUserStore()
const notificationStore = useNotificationStore()

const loading = ref(false)
const submitLoading = ref(false)
const crawlLoading = ref(false)
const dialogVisible = ref(false)
const detailDialogVisible = ref(false)
const formRef = ref<FormInstance>()
const dialogMode = ref<'create' | 'edit'>('create')
const activeTab = ref('all')

const notificationList = ref<NotificationWithConferenceDDL[]>([])
const conferenceDDLList = ref<ConferenceDDL[]>([])
const total = ref(0)
const currentNotification = ref<NotificationWithConferenceDDL | null>(null)

const queryParams = reactive({
  page: 1,
  limit: 10
})

const filterForm = reactive({
  type: '',
  source: '',
  is_read: undefined as boolean | undefined,
  sort_by: 'created_at',
  sort_order: 'desc',
  keyword: ''
})

const notificationForm = reactive({
  id: 0,
  title: '',
  content: '',
  type: 'general',
  priority: 1,
  expires_at: null as string | null
})

const formRules: FormRules = {
  title: [{ required: true, message: '请输入通知标题', trigger: 'blur' }]
}

const canManageNotifications = computed(() => {
  return userStore.isAdmin || userStore.isTeacher
})

const getNotificationType = (type: string) => {
  const map: Record<string, string> = {
    general: 'primary',
    cleaning: 'success',
    conference_ddl: 'warning',
    info: 'primary',
    warning: 'warning',
    error: 'danger',
    success: 'success'
  }
  return map[type] || 'info'
}

const getNotificationTypeText = (type: string) => {
  const map: Record<string, string> = {
    general: '日常事务',
    cleaning: '卫生打扫',
    conference_ddl: '会议DDL',
    info: '一般信息',
    warning: '重要提醒',
    error: '错误提示',
    success: '成功通知'
  }
  return map[type] || type
}

const getConferenceLevelType = (level: string) => {
  const map: Record<string, string> = {
    A: 'danger',
    B: 'warning',
    C: 'info'
  }
  return map[level] || 'info'
}

const formatTime = (time: string) => {
  if (!time) return ''
  return new Date(time).toLocaleString('zh-CN')
}

const formatDate = (date: string) => {
  if (!date) return ''
  return new Date(date).toLocaleDateString('zh-CN')
}

const formatDateTime = (dateTime: string) => {
  if (!dateTime) return ''
  const date = new Date(dateTime)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

const truncateContent = (content: string) => {
  if (!content) return ''
  return content.length > 150 ? content.substring(0, 150) + '...' : content
}

const isDeadlineUrgent = (deadline: string) => {
  if (!deadline) return false
  const deadlineDate = new Date(deadline)
  const now = new Date()
  const diffDays = Math.ceil((deadlineDate.getTime() - now.getTime()) / (1000 * 60 * 60 * 24))
  return diffDays <= 7 && diffDays >= 0
}

const getDaysRemaining = (deadline: string) => {
  if (!deadline) return ''
  const deadlineDate = new Date(deadline)
  const now = new Date()
  const diffMs = deadlineDate.getTime() - now.getTime()
  const diffDays = Math.ceil(diffMs / (1000 * 60 * 60 * 24))
  
  if (diffDays < 0) return '已过期'
  if (diffDays === 0) return '今天截止'
  if (diffDays === 1) return '明天截止'
  return `还剩 ${diffDays} 天`
}

const disabledDate = (time: Date) => {
  return time.getTime() < Date.now() - 8.64e7
}

const fetchData = async () => {
  loading.value = true
  try {
    if (activeTab.value === 'all') {
      const params: any = {
        skip: (queryParams.page - 1) * queryParams.limit,
        limit: queryParams.limit,
        sort_by: filterForm.sort_by,
        sort_order: filterForm.sort_order
      }
      
      if (filterForm.type) params.type = filterForm.type
      if (filterForm.source) params.source = filterForm.source
      if (filterForm.is_read !== undefined) params.is_read = filterForm.is_read
      if (filterForm.keyword) params.keyword = filterForm.keyword
      
      const response = await notificationApi.getNotifications(params)
      notificationList.value = response.data
      total.value = response.data.length
    } else {
      const params: any = {
        skip: (queryParams.page - 1) * queryParams.limit,
        limit: queryParams.limit,
        is_expired: false,
        sort_by: 'deadline_date',
        sort_order: 'asc'
      }
      
      if (filterForm.keyword) params.keyword = filterForm.keyword
      
      const response = await notificationApi.getConferenceDDLs(params)
      conferenceDDLList.value = response.data
      total.value = response.data.length
    }
  } catch (error) {
    ElMessage.error('获取数据失败')
  } finally {
    loading.value = false
  }
}

const handleFilterChange = () => {
  queryParams.page = 1
  fetchData()
}

const handleSearch = () => {
  queryParams.page = 1
  fetchData()
}

const handleResetFilter = () => {
  filterForm.type = ''
  filterForm.source = ''
  filterForm.is_read = undefined
  filterForm.sort_by = 'created_at'
  filterForm.sort_order = 'desc'
  filterForm.keyword = ''
  queryParams.page = 1
  fetchData()
}

const handleTabChange = () => {
  queryParams.page = 1
  fetchData()
}

const handleAddNotification = () => {
  dialogMode.value = 'create'
  notificationForm.id = 0
  notificationForm.title = ''
  notificationForm.content = ''
  notificationForm.type = 'general'
  notificationForm.priority = 1
  notificationForm.expires_at = null
  dialogVisible.value = true
}

const handleEditNotification = (notification: Notification) => {
  dialogMode.value = 'edit'
  notificationForm.id = notification.id
  notificationForm.title = notification.title
  notificationForm.content = notification.content || ''
  notificationForm.type = notification.type
  notificationForm.priority = notification.priority
  notificationForm.expires_at = notification.expires_at || null
  dialogVisible.value = true
}

const handleViewNotification = async (notification: NotificationWithConferenceDDL) => {
  if (!notification.is_read) {
    try {
      await notificationApi.markAsRead(notification.id)
      notification.is_read = true
      notificationStore.fetchUnreadCount()
    } catch (error) {
      console.error('标记已读失败:', error)
    }
  }
  
  try {
    const response = await notificationApi.getNotification(notification.id)
    currentNotification.value = response.data
    detailDialogVisible.value = true
  } catch (error) {
    ElMessage.error('获取通知详情失败')
  }
}

const handleSubmitNotification = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (valid) {
      submitLoading.value = true
      try {
        const data = {
          title: notificationForm.title,
          content: notificationForm.content,
          type: notificationForm.type,
          priority: notificationForm.priority,
          source: 'manual' as const,
          expires_at: notificationForm.expires_at || undefined
        }
        
        if (dialogMode.value === 'create') {
          await notificationApi.createNotification(data)
          ElMessage.success('发布成功')
        } else {
          await notificationApi.updateNotification(notificationForm.id, data)
          ElMessage.success('保存成功')
        }
        
        dialogVisible.value = false
        fetchData()
        notificationStore.fetchUnreadCount()
      } catch (error: any) {
        ElMessage.error(error.response?.data?.detail || '操作失败')
      } finally {
        submitLoading.value = false
      }
    }
  })
}

const handleDeleteNotification = (notification: Notification) => {
  ElMessageBox.confirm('确定要删除这条通知吗？', '提示', {
    type: 'warning'
  }).then(async () => {
    try {
      await notificationApi.deleteNotification(notification.id)
      ElMessage.success('删除成功')
      fetchData()
      notificationStore.fetchUnreadCount()
    } catch (error) {
      ElMessage.error('删除失败')
    }
  }).catch(() => {})
}

const handleDeleteConferenceDDL = (ddl: ConferenceDDL) => {
  ElMessageBox.confirm('确定要删除这条会议DDL信息吗？', '提示', {
    type: 'warning'
  }).then(async () => {
    try {
      await notificationApi.deleteConferenceDDL(ddl.id)
      ElMessage.success('删除成功')
      fetchData()
    } catch (error) {
      ElMessage.error('删除失败')
    }
  }).catch(() => {})
}

const handleMarkAllRead = () => {
  ElMessageBox.confirm('确定要将所有通知标记为已读吗？', '提示', {
    type: 'info'
  }).then(async () => {
    try {
      await notificationApi.markAllAsRead()
      ElMessage.success('操作成功')
      notificationList.value.forEach(item => {
        item.is_read = true
      })
      notificationStore.fetchUnreadCount()
    } catch (error) {
      ElMessage.error('操作失败')
    }
  }).catch(() => {})
}

const handleTriggerCrawl = async () => {
  crawlLoading.value = true
  try {
    const response = await notificationApi.triggerManualCrawl()
    if (response.data.success) {
      ElMessage.success(response.data.message)
      fetchData()
    } else {
      ElMessage.error(response.data.message)
    }
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '同步失败')
  } finally {
    crawlLoading.value = false
  }
}

onMounted(() => {
  fetchData()
  notificationStore.fetchUnreadCount()
})
</script>

<style scoped>
.notification-container {
  max-width: 1200px;
  margin: 0 auto;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.page-title {
  margin: 0;
  font-size: 24px;
  font-weight: 600;
  color: #303133;
}

.filter-card,
.action-card {
  margin-bottom: 20px;
  border-radius: 12px;
  border: none;
}

.filter-form {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.notification-card {
  cursor: pointer;
  transition: all 0.3s;
  border-radius: 8px;
  border: none;
}

.notification-card:hover {
  transform: translateX(4px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.notification-card.is-read {
  opacity: 0.7;
}

.notification-card.is-high-priority {
  border-left: 4px solid #f56c6c;
}

.notification-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 12px;
}

.notification-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  flex-wrap: wrap;
}

.unread-dot {
  color: #f56c6c;
  font-size: 8px;
}

.notification-actions {
  display: flex;
  align-items: center;
  gap: 8px;
}

.notification-content {
  font-size: 14px;
  color: #606266;
  margin: 0;
  line-height: 1.6;
  white-space: pre-wrap;
}

.notification-meta {
  margin-top: 12px;
}

.conference-info {
  background-color: #f5f7fa;
  padding: 16px;
  border-radius: 8px;
}

.conference-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 12px;
}

.conference-name {
  font-size: 15px;
  font-weight: 600;
  color: #303133;
}

.conference-details {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.detail-item {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  color: #606266;
}

.conference-link {
  color: #409eff;
  text-decoration: none;
}

.conference-link:hover {
  text-decoration: underline;
}

.pagination-container {
  display: flex;
  justify-content: center;
  padding-top: 20px;
}

.notification-detail {
  padding: 10px 0;
}

.detail-header {
  margin-bottom: 20px;
}

.detail-header h3 {
  margin: 0 0 12px 0;
  font-size: 20px;
  font-weight: 600;
  color: #303133;
}

.detail-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  align-items: center;
}

.meta-text {
  font-size: 13px;
  color: #909399;
}

.detail-content p {
  font-size: 15px;
  line-height: 1.8;
  color: #303133;
  white-space: pre-wrap;
  margin: 0;
}

.detail-conference h4 {
  margin: 0 0 16px 0;
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.conference-name-cell {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.conference-name-en {
  font-size: 12px;
  color: #909399;
}

.deadline-cell {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.deadline-cell .urgent {
  color: #f56c6c;
  font-weight: 600;
}

:deep(.el-timeline-item__timestamp) {
  color: #909399;
}
</style>
