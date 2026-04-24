import { defineStore } from 'pinia'
import { ref } from 'vue'
import { notificationApi } from '../api'

export const useNotificationStore = defineStore('notification', () => {
  const unreadCount = ref(0)
  const notifications = ref<any[]>([])

  const fetchUnreadCount = async () => {
    try {
      const response = await notificationApi.getUnreadCount()
      unreadCount.value = response.data.count
    } catch (error) {
      console.error('获取未读通知数量失败:', error)
    }
  }

  const fetchNotifications = async () => {
    try {
      const response = await notificationApi.getNotifications({ limit: 20 })
      notifications.value = response.data
    } catch (error) {
      console.error('获取通知列表失败:', error)
    }
  }

  const markAsRead = async (id: number) => {
    try {
      await notificationApi.markAsRead(id)
      await fetchUnreadCount()
    } catch (error) {
      console.error('标记已读失败:', error)
    }
  }

  const markAllAsRead = async () => {
    try {
      await notificationApi.markAllAsRead()
      unreadCount.value = 0
    } catch (error) {
      console.error('标记全部已读失败:', error)
    }
  }

  return {
    unreadCount,
    notifications,
    fetchUnreadCount,
    fetchNotifications,
    markAsRead,
    markAllAsRead
  }
})