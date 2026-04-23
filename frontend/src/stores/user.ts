import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { User } from '../types'
import { authApi } from '../api'

export const useUserStore = defineStore('user', () => {
  const token = ref<string | null>(localStorage.getItem('token'))
  const userInfo = ref<User | null>(null)

  const isLoggedIn = computed(() => !!token.value)
  const isAdmin = computed(() => userInfo.value?.role === 'admin')
  const isTeacher = computed(() => userInfo.value?.role === 'teacher' || userInfo.value?.role === 'admin')
  const isStudent = computed(() => userInfo.value?.role === 'student')

  const setToken = (newToken: string) => {
    token.value = newToken
    localStorage.setItem('token', newToken)
  }

  const setUser = (user: User) => {
    userInfo.value = user
    localStorage.setItem('user', JSON.stringify(user))
  }

  const login = async (username: string, password: string) => {
    const response = await authApi.login({ username, password })
    setToken(response.data.access_token)
    setUser(response.data.user)
    return response.data
  }

  const register = async (userData: any) => {
    const response = await authApi.register(userData)
    return response.data
  }

  const logout = () => {
    token.value = null
    userInfo.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('user')
  }

  const fetchUserInfo = async () => {
    if (!token.value) return null
    try {
      const response = await authApi.getCurrentUser()
      setUser(response.data)
      return response.data
    } catch (error) {
      logout()
      return null
    }
  }

  const initFromStorage = () => {
    const storedUser = localStorage.getItem('user')
    if (storedUser) {
      try {
        userInfo.value = JSON.parse(storedUser)
      } catch {
        userInfo.value = null
      }
    }
  }

  return {
    token,
    userInfo,
    isLoggedIn,
    isAdmin,
    isTeacher,
    isStudent,
    setToken,
    setUser,
    login,
    register,
    logout,
    fetchUserInfo,
    initFromStorage
  }
})