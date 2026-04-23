<template>
  <div class="notification-container">
    <div class="page-header">
      <h2 class="page-title">通知公告</h2>
      <el-button v-if="userStore.isTeacher" type="primary" @click="handleAdd">
        <el-icon><Plus /></el-icon>
        发布通知
      </el-button>
    </div>

    <el-card class="action-card">
      <el-space>
        <el-button type="primary" link @click="handleMarkAllRead">
          <el-icon><Checked /></el-icon>
          全部已读
        </el-button>
        <el-badge :value="notificationStore.unreadCount" class="item">
          <span>未读: {{ notificationStore.unreadCount }}</span>
        </el-badge>
      </el-space>
    </el-card>

    <el-timeline>
      <el-timeline-item
        v-for="notification in notificationList"
        :key="notification.id"
        :type="getTypeType(notification.type)"
        :timestamp="formatTime(notification.created_at)"
        placement="top"
      >
        <el-card
          class="notification-card"
          :class="{ 'is-read': notification.is_read }"
          shadow="hover"
          @click="handleRead(notification)"
        >
          <div class="notification-header">
            <div class="notification-title">
              <el-icon v-if="!notification.is_read" class="unread-dot"><Circle /></el-icon>
              <span>{{ notification.title }}</span>
            </div>
            <el-tag :type="getTypeType(notification.type)" size="small">
              {{ getTypeText(notification.type) }}
            </el-tag>
          </div>
          <p class="notification-content" v-if="notification.content">
            {{ notification.content }}
          </p>
        </el-card>
      </el-timeline-item>
    </el-timeline>
    
    <el-empty v-if="notificationList.length === 0" description="暂无通知" />
    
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

    <el-dialog v-model="dialogVisible" title="发布通知" width="500px">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="80px">
        <el-form-item label="标题" prop="title">
          <el-input v-model="form.title" placeholder="请输入通知标题" />
        </el-form-item>
        <el-form-item label="类型" prop="type">
          <el-select v-model="form.type" placeholder="请选择类型" style="width: 100%">
            <el-option label="一般信息" value="info" />
            <el-option label="重要提醒" value="warning" />
            <el-option label="错误提示" value="error" />
            <el-option label="成功通知" value="success" />
          </el-select>
        </el-form-item>
        <el-form-item label="内容" prop="content">
          <el-input v-model="form.content" type="textarea" :rows="4" placeholder="请输入通知内容" />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" :loading="submitLoading" @click="handleSubmit">发布</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox, type FormInstance, type FormRules } from 'element-plus'
import { Plus, Checked, Circle } from '@element-plus/icons-vue'
import { useUserStore, useNotificationStore } from '../../stores'
import { notificationApi } from '../../api'
import type { Notification } from '../../types'

const userStore = useUserStore()
const notificationStore = useNotificationStore()

const loading = ref(false)
const submitLoading = ref(false)
const dialogVisible = ref(false)
const formRef = ref<FormInstance>()
const notificationList = ref<Notification[]>([])
const total = ref(0)

const queryParams = reactive({
  page: 1,
  limit: 10
})

const form = reactive({
  title: '',
  content: '',
  type: 'info'
})

const rules: FormRules = {
  title: [{ required: true, message: '请输入通知标题', trigger: 'blur' }]
}

const getTypeType = (type: string) => {
  const map: Record<string, string> = {
    info: 'primary',
    warning: 'warning',
    error: 'danger',
    success: 'success'
  }
  return map[type] || 'info'
}

const getTypeText = (type: string) => {
  const map: Record<string, string> = {
    info: '一般信息',
    warning: '重要提醒',
    error: '错误提示',
    success: '成功通知'
  }
  return map[type] || type
}

const formatTime = (time: string) => {
  return new Date(time).toLocaleString('zh-CN')
}

const fetchData = async () => {
  loading.value = true
  try {
    const params: any = {
      skip: (queryParams.page - 1) * queryParams.limit,
      limit: queryParams.limit
    }
    
    const response = await notificationApi.getNotifications(params)
    notificationList.value = response.data
    total.value = response.data.length
  } catch (error) {
    ElMessage.error('获取通知列表失败')
  } finally {
    loading.value = false
  }
}

const handleAdd = () => {
  Object.assign(form, {
    title: '',
    content: '',
    type: 'info'
  })
  dialogVisible.value = true
}

const handleSubmit = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (valid) {
      submitLoading.value = true
      try {
        await notificationApi.createNotification(form)
        ElMessage.success('发布成功')
        dialogVisible.value = false
        fetchData()
        notificationStore.fetchUnreadCount()
      } catch (error: any) {
        ElMessage.error(error.response?.data?.detail || '发布失败')
      } finally {
        submitLoading.value = false
      }
    }
  })
}

const handleRead = async (notification: Notification) => {
  if (!notification.is_read) {
    try {
      await notificationApi.markAsRead(notification.id)
      notification.is_read = true
      notificationStore.fetchUnreadCount()
    } catch (error) {
      console.error('标记已读失败:', error)
    }
  }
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

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.notification-container {
  max-width: 1000px;
  margin: 0 auto;
}

.action-card {
  margin-bottom: 20px;
  border-radius: 12px;
  border: none;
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

.notification-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.notification-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.unread-dot {
  color: #f56c6c;
  font-size: 8px;
}

.notification-content {
  font-size: 14px;
  color: #606266;
  margin: 0;
  line-height: 1.6;
}

.pagination-container {
  display: flex;
  justify-content: center;
  padding-top: 20px;
}
</style>