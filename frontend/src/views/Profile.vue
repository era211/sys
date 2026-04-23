<template>
  <div class="profile-container">
    <div class="page-header">
      <h2 class="page-title">个人中心</h2>
    </div>

    <el-row :gutter="20">
      <el-col :xs="24" :sm="24" :md="8" :lg="8">
        <el-card class="info-card" shadow="hover">
          <div class="avatar-section">
            <el-avatar :size="100" class="user-avatar">
              {{ userStore.userInfo?.name?.charAt(0) }}
            </el-avatar>
            <h3 class="user-name">{{ userStore.userInfo?.name }}</h3>
            <el-tag :type="getRoleType(userStore.userInfo?.role || '')" size="large">
              {{ getRoleText(userStore.userInfo?.role || '') }}
            </el-tag>
          </div>
          <el-divider />
          <div class="info-list">
            <div class="info-item">
              <el-icon><User /></el-icon>
              <span class="label">用户名</span>
              <span class="value">{{ userStore.userInfo?.username }}</span>
            </div>
            <div class="info-item">
              <el-icon><Message /></el-icon>
              <span class="label">邮箱</span>
              <span class="value">{{ userStore.userInfo?.email || '-' }}</span>
            </div>
            <div class="info-item">
              <el-icon><Phone /></el-icon>
              <span class="label">手机号</span>
              <span class="value">{{ userStore.userInfo?.phone || '-' }}</span>
            </div>
            <div class="info-item" v-if="userStore.userInfo?.student_id">
              <el-icon><Document /></el-icon>
              <span class="label">学号</span>
              <span class="value">{{ userStore.userInfo?.student_id }}</span>
            </div>
            <div class="info-item" v-if="userStore.userInfo?.major">
              <el-icon><Reading /></el-icon>
              <span class="label">专业</span>
              <span class="value">{{ userStore.userInfo?.major }}</span>
            </div>
            <div class="info-item" v-if="userStore.userInfo?.grade">
              <el-icon><Calendar /></el-icon>
              <span class="label">年级</span>
              <span class="value">{{ userStore.userInfo?.grade }}</span>
            </div>
            <div class="info-item" v-if="userStore.userInfo?.advisor">
              <el-icon><UserFilled /></el-icon>
              <span class="label">导师</span>
              <span class="value">{{ userStore.userInfo?.advisor }}</span>
            </div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :xs="24" :sm="24" :md="16" :lg="16">
        <el-card class="edit-card">
          <template #header>
            <div class="card-header">
              <span>编辑个人信息</span>
            </div>
          </template>
          
          <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
            <el-row :gutter="20">
              <el-col :span="12">
                <el-form-item label="姓名" prop="name">
                  <el-input v-model="form.name" placeholder="请输入姓名" />
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="邮箱" prop="email">
                  <el-input v-model="form.email" placeholder="请输入邮箱" />
                </el-form-item>
              </el-col>
            </el-row>
            <el-row :gutter="20">
              <el-col :span="12">
                <el-form-item label="手机号" prop="phone">
                  <el-input v-model="form.phone" placeholder="请输入手机号" />
                </el-form-item>
              </el-col>
              <el-col :span="12" v-if="userStore.isStudent">
                <el-form-item label="学号" prop="student_id">
                  <el-input v-model="form.student_id" placeholder="请输入学号" />
                </el-form-item>
              </el-col>
            </el-row>
            <el-row :gutter="20" v-if="userStore.isStudent">
              <el-col :span="12">
                <el-form-item label="专业" prop="major">
                  <el-input v-model="form.major" placeholder="请输入专业" />
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="年级" prop="grade">
                  <el-input v-model="form.grade" placeholder="请输入年级" />
                </el-form-item>
              </el-col>
            </el-row>
            <el-form-item label="导师" prop="advisor" v-if="userStore.isStudent">
              <el-input v-model="form.advisor" placeholder="请输入导师姓名" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" :loading="submitLoading" @click="handleSubmit">
                保存修改
              </el-button>
            </el-form-item>
          </el-form>
        </el-card>

        <el-card class="password-card" style="margin-top: 20px;">
          <template #header>
            <div class="card-header">
              <span>修改密码</span>
            </div>
          </template>
          
          <el-form ref="passwordFormRef" :model="passwordForm" :rules="passwordRules" label-width="120px">
            <el-form-item label="当前密码" prop="oldPassword">
              <el-input v-model="passwordForm.oldPassword" type="password" placeholder="请输入当前密码" show-password />
            </el-form-item>
            <el-form-item label="新密码" prop="newPassword">
              <el-input v-model="passwordForm.newPassword" type="password" placeholder="请输入新密码" show-password />
            </el-form-item>
            <el-form-item label="确认新密码" prop="confirmPassword">
              <el-input v-model="passwordForm.confirmPassword" type="password" placeholder="请确认新密码" show-password />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" :loading="passwordLoading" @click="handleChangePassword">
                修改密码
              </el-button>
            </el-form-item>
          </el-form>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, type FormInstance, type FormRules } from 'element-plus'
import {
  User, Message, Phone, Document, Reading, Calendar, UserFilled
} from '@element-plus/icons-vue'
import { useUserStore } from '../stores'
import { userApi, authApi } from '../api'

const userStore = useUserStore()

const submitLoading = ref(false)
const passwordLoading = ref(false)
const formRef = ref<FormInstance>()
const passwordFormRef = ref<FormInstance>()

const form = reactive({
  name: '',
  email: '',
  phone: '',
  student_id: '',
  major: '',
  grade: '',
  advisor: ''
})

const passwordForm = reactive({
  oldPassword: '',
  newPassword: '',
  confirmPassword: ''
})

const validatePass = (rule: any, value: string, callback: any) => {
  if (value === '') {
    callback(new Error('请输入密码'))
  } else if (value.length < 6) {
    callback(new Error('密码长度不能少于6位'))
  } else {
    if (passwordForm.confirmPassword !== '') {
      passwordFormRef.value?.validateField('confirmPassword')
    }
    callback()
  }
}

const validatePass2 = (rule: any, value: string, callback: any) => {
  if (value === '') {
    callback(new Error('请确认密码'))
  } else if (value !== passwordForm.newPassword) {
    callback(new Error('两次输入密码不一致!'))
  } else {
    callback()
  }
}

const rules: FormRules = {
  name: [{ required: true, message: '请输入姓名', trigger: 'blur' }]
}

const passwordRules: FormRules = {
  oldPassword: [{ required: true, message: '请输入当前密码', trigger: 'blur' }],
  newPassword: [{ required: true, validator: validatePass, trigger: 'blur' }],
  confirmPassword: [{ required: true, validator: validatePass2, trigger: 'blur' }]
}

const getRoleType = (role: string) => {
  const map: Record<string, string> = {
    admin: 'danger',
    teacher: 'warning',
    student: 'primary'
  }
  return map[role] || 'info'
}

const getRoleText = (role: string) => {
  const map: Record<string, string> = {
    admin: '管理员',
    teacher: '教师',
    student: '学生'
  }
  return map[role] || role
}

const handleSubmit = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (valid) {
      submitLoading.value = true
      try {
        const updateData: any = {
          name: form.name,
          email: form.email || undefined,
          phone: form.phone || undefined,
          student_id: form.student_id || undefined,
          major: form.major || undefined,
          grade: form.grade || undefined,
          advisor: form.advisor || undefined
        }
        
        await userApi.updateUser(userStore.userInfo!.id, updateData)
        ElMessage.success('修改成功')
        userStore.fetchUserInfo()
      } catch (error: any) {
        ElMessage.error(error.response?.data?.detail || '修改失败')
      } finally {
        submitLoading.value = false
      }
    }
  })
}

const handleChangePassword = async () => {
  if (!passwordFormRef.value) return
  
  await passwordFormRef.value.validate(async (valid) => {
    if (valid) {
      passwordLoading.value = true
      try {
        await authApi.changePassword(passwordForm.oldPassword, passwordForm.newPassword)
        ElMessage.success('密码修改成功')
        passwordForm.oldPassword = ''
        passwordForm.newPassword = ''
        passwordForm.confirmPassword = ''
      } catch (error: any) {
        ElMessage.error(error.response?.data?.detail || '密码修改失败')
      } finally {
        passwordLoading.value = false
      }
    }
  })
}

onMounted(() => {
  if (userStore.userInfo) {
    form.name = userStore.userInfo.name || ''
    form.email = userStore.userInfo.email || ''
    form.phone = userStore.userInfo.phone || ''
    form.student_id = userStore.userInfo.student_id || ''
    form.major = userStore.userInfo.major || ''
    form.grade = userStore.userInfo.grade || ''
    form.advisor = userStore.userInfo.advisor || ''
  }
})
</script>

<style scoped>
.profile-container {
  max-width: 1200px;
}

.info-card {
  border-radius: 12px;
  border: none;
}

.avatar-section {
  text-align: center;
  padding: 20px 0;
}

.user-avatar {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  font-size: 40px;
  font-weight: bold;
}

.user-name {
  font-size: 20px;
  font-weight: 600;
  color: #303133;
  margin: 16px 0 12px 0;
}

.info-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.info-item {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 14px;
}

.info-item .el-icon {
  color: #909399;
  font-size: 18px;
}

.info-item .label {
  color: #909399;
  min-width: 60px;
}

.info-item .value {
  color: #303133;
  flex: 1;
}

.edit-card,
.password-card {
  border-radius: 12px;
  border: none;
}
</style>