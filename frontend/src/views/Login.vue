<template>
  <div class="login-container">
    <div class="login-box">
      <div class="login-header">
        <div class="logo">
          <el-icon :size="48" color="#409eff"><Monitor /></el-icon>
        </div>
        <h1 class="title">研究生实验室管理系统</h1>
        <p class="subtitle">{{ isLoginMode ? '欢迎登录，请输入您的账户信息' : '欢迎注册，请填写您的信息' }}</p>
      </div>
      
      <el-tabs v-model="activeTab" class="mode-tabs" @tab-change="handleTabChange">
        <el-tab-pane label="登录" name="login">
          <el-form
            ref="loginFormRef"
            :model="loginForm"
            :rules="loginRules"
            class="login-form"
          >
            <el-form-item prop="username">
              <el-input
                v-model="loginForm.username"
                placeholder="请输入用户名"
                size="large"
                prefix-icon="User"
                @keyup.enter="handleLogin"
              />
            </el-form-item>
            
            <el-form-item prop="password">
              <el-input
                v-model="loginForm.password"
                type="password"
                placeholder="请输入密码"
                size="large"
                prefix-icon="Lock"
                show-password
                @keyup.enter="handleLogin"
              />
            </el-form-item>
            
            <el-form-item>
              <el-checkbox v-model="rememberMe">记住密码</el-checkbox>
            </el-form-item>
            
            <el-form-item>
              <el-button
                type="primary"
                size="large"
                :loading="loading"
                class="login-btn"
                @click="handleLogin"
              >
                {{ loading ? '登录中...' : '登 录' }}
              </el-button>
            </el-form-item>
          </el-form>
          
          <div class="login-footer" v-show="isLoginMode">
            <div class="quick-login">
              <span>快速登录：</span>
              <el-tag type="primary" effect="plain" class="quick-tag" @click="quickLogin('admin')">
                管理员
              </el-tag>
              <el-tag type="success" effect="plain" class="quick-tag" @click="quickLogin('teacher')">
                教师
              </el-tag>
              <el-tag type="warning" effect="plain" class="quick-tag" @click="quickLogin('student')">
                学生
              </el-tag>
            </div>
            <p class="hint">默认账户: admin/admin123, teacher/teacher123, student/student123</p>
          </div>
        </el-tab-pane>
        
        <el-tab-pane label="注册" name="register">
          <el-form
            ref="registerFormRef"
            :model="registerForm"
            :rules="registerRules"
            class="login-form"
            label-width="80px"
          >
            <el-form-item label="用户名" prop="username">
              <el-input
                v-model="registerForm.username"
                placeholder="请输入用户名"
                size="large"
                prefix-icon="User"
              />
            </el-form-item>
            
            <el-form-item label="姓名" prop="name">
              <el-input
                v-model="registerForm.name"
                placeholder="请输入真实姓名"
                size="large"
              />
            </el-form-item>
            
            <el-form-item label="邮箱" prop="email">
              <el-input
                v-model="registerForm.email"
                placeholder="请输入邮箱（选填）"
                size="large"
              />
            </el-form-item>
            
            <el-form-item label="角色" prop="role">
              <el-select v-model="registerForm.role" placeholder="请选择角色" size="large" style="width: 100%" disabled>
                <el-option label="学生" value="student" />
              </el-select>
              <span class="form-hint">注册默认角色为学生，如需教师权限请联系管理员</span>
            </el-form-item>
            
            <el-form-item label="密码" prop="password">
              <el-input
                v-model="registerForm.password"
                type="password"
                placeholder="请输入密码（至少6位）"
                size="large"
                prefix-icon="Lock"
                show-password
              />
            </el-form-item>
            
            <el-form-item label="确认密码" prop="confirmPassword">
              <el-input
                v-model="registerForm.confirmPassword"
                type="password"
                placeholder="请再次输入密码"
                size="large"
                prefix-icon="Lock"
                show-password
              />
            </el-form-item>
            
            <el-form-item v-if="registerForm.role === 'student'">
              <el-divider content-position="left">学生信息（选填）</el-divider>
            </el-form-item>
            
            <el-form-item label="学号" prop="student_id" v-if="registerForm.role === 'student'">
              <el-input
                v-model="registerForm.student_id"
                placeholder="请输入学号"
                size="large"
              />
            </el-form-item>
            
            <el-form-item label="专业" prop="major" v-if="registerForm.role === 'student'">
              <el-input
                v-model="registerForm.major"
                placeholder="请输入专业"
                size="large"
              />
            </el-form-item>
            
            <el-form-item label="年级" prop="grade" v-if="registerForm.role === 'student'">
              <el-input
                v-model="registerForm.grade"
                placeholder="请输入年级，如：2024级"
                size="large"
              />
            </el-form-item>
            
            <el-form-item label="导师" prop="advisor" v-if="registerForm.role === 'student'">
              <el-input
                v-model="registerForm.advisor"
                placeholder="请输入导师姓名"
                size="large"
              />
            </el-form-item>
            
            <el-form-item>
              <el-button
                type="primary"
                size="large"
                :loading="registerLoading"
                class="login-btn"
                @click="handleRegister"
              >
                {{ registerLoading ? '注册中...' : '注 册' }}
              </el-button>
            </el-form-item>
          </el-form>
        </el-tab-pane>
      </el-tabs>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage, type FormInstance, type FormRules } from 'element-plus'
import { Monitor, User, Lock } from '@element-plus/icons-vue'
import { useUserStore } from '../stores'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

const loginFormRef = ref<FormInstance>()
const registerFormRef = ref<FormInstance>()
const loading = ref(false)
const registerLoading = ref(false)
const rememberMe = ref(false)
const activeTab = ref('login')

const isLoginMode = computed(() => activeTab.value === 'login')

const loginForm = reactive({
  username: '',
  password: ''
})

const registerForm = reactive({
  username: '',
  name: '',
  email: '',
  role: 'student',
  password: '',
  confirmPassword: '',
  student_id: '',
  major: '',
  grade: '',
  advisor: ''
})

const validatePass = (rule: any, value: string, callback: any) => {
  if (value === '') {
    callback(new Error('请输入密码'))
  } else if (value.length < 6) {
    callback(new Error('密码长度不能少于6位'))
  } else {
    callback()
  }
}

const validatePass2 = (rule: any, value: string, callback: any) => {
  if (value === '') {
    callback(new Error('请确认密码'))
  } else if (value !== registerForm.password) {
    callback(new Error('两次输入密码不一致!'))
  } else {
    callback()
  }
}

const loginRules: FormRules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
}

const registerRules: FormRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 2, max: 50, message: '用户名长度在2到50个字符', trigger: 'blur' }
  ],
  name: [
    { required: true, message: '请输入姓名', trigger: 'blur' },
    { min: 2, max: 50, message: '姓名长度在2到50个字符', trigger: 'blur' }
  ],
  email: [
    { type: 'email', message: '请输入正确的邮箱地址', trigger: 'blur' }
  ],
  role: [
    { required: true, message: '请选择角色', trigger: 'change' }
  ],
  password: [
    { required: true, validator: validatePass, trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, validator: validatePass2, trigger: 'blur' }
  ]
}

const handleTabChange = () => {
  loginFormRef.value?.resetFields()
  registerFormRef.value?.resetFields()
}

const handleLogin = async () => {
  if (!loginFormRef.value) return
  
  await loginFormRef.value.validate(async (valid) => {
    if (valid) {
      loading.value = true
      try {
        await userStore.login(loginForm.username, loginForm.password)
        ElMessage.success('登录成功')
        
        if (rememberMe.value) {
          localStorage.setItem('rememberedUsername', loginForm.username)
          localStorage.setItem('rememberedPassword', loginForm.password)
        } else {
          localStorage.removeItem('rememberedUsername')
          localStorage.removeItem('rememberedPassword')
        }
        
        const redirect = route.query.redirect as string || '/'
        router.push(redirect)
      } catch (error: any) {
        ElMessage.error(error.response?.data?.detail || '登录失败，请检查用户名和密码')
      } finally {
        loading.value = false
      }
    }
  })
}

const handleRegister = async () => {
  if (!registerFormRef.value) return
  
  await registerFormRef.value.validate(async (valid) => {
    if (valid) {
      registerLoading.value = true
      try {
        const registerData: any = {
          username: registerForm.username,
          name: registerForm.name,
          password: registerForm.password,
          role: registerForm.role
        }
        
        if (registerForm.email) {
          registerData.email = registerForm.email
        }
        if (registerForm.role === 'student') {
          if (registerForm.student_id) registerData.student_id = registerForm.student_id
          if (registerForm.major) registerData.major = registerForm.major
          if (registerForm.grade) registerData.grade = registerForm.grade
          if (registerForm.advisor) registerData.advisor = registerForm.advisor
        }
        
        await userStore.register(registerData)
        ElMessage.success('注册成功，请登录')
        activeTab.value = 'login'
        loginForm.username = registerForm.username
        loginForm.password = registerForm.password
        registerFormRef.value?.resetFields()
      } catch (error: any) {
        ElMessage.error(error.response?.data?.detail || '注册失败，请稍后重试')
      } finally {
        registerLoading.value = false
      }
    }
  })
}

const quickLogin = (type: string) => {
  if (type === 'admin') {
    loginForm.username = 'admin'
    loginForm.password = 'admin123'
  } else if (type === 'teacher') {
    loginForm.username = 'teacher'
    loginForm.password = 'teacher123'
  } else {
    loginForm.username = 'student'
    loginForm.password = 'student123'
  }
}

onMounted(() => {
  const savedUsername = localStorage.getItem('rememberedUsername')
  const savedPassword = localStorage.getItem('rememberedPassword')
  if (savedUsername && savedPassword) {
    loginForm.username = savedUsername
    loginForm.password = savedPassword
    rememberMe.value = true
  }
})
</script>

<style scoped>
.login-container {
  min-height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  position: relative;
  overflow: hidden;
}

.login-container::before {
  content: '';
  position: absolute;
  width: 200%;
  height: 200%;
  background: radial-gradient(circle, rgba(255,255,255,0.1) 1px, transparent 1px);
  background-size: 50px 50px;
  animation: bgMove 20s linear infinite;
}

@keyframes bgMove {
  0% { transform: translate(0, 0); }
  100% { transform: translate(-50px, -50px); }
}

.login-box {
  width: 420px;
  padding: 40px;
  background: rgba(255, 255, 255, 0.95);
  border-radius: 16px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
  position: relative;
  z-index: 1;
}

.login-header {
  text-align: center;
  margin-bottom: 32px;
}

.logo {
  margin-bottom: 16px;
}

.title {
  font-size: 24px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 8px;
}

.subtitle {
  font-size: 14px;
  color: #909399;
}

.login-form {
  margin-bottom: 24px;
}

.login-btn {
  width: 100%;
  font-size: 16px;
  font-weight: 500;
}

.login-footer {
  text-align: center;
}

.quick-login {
  margin-bottom: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  flex-wrap: wrap;
}

.quick-login span {
  color: #909399;
  font-size: 13px;
}

.quick-tag {
  cursor: pointer;
  transition: all 0.3s;
}

.quick-tag:hover {
  transform: scale(1.05);
}

.hint {
  font-size: 12px;
  color: #c0c4cc;
}

.mode-tabs {
  margin-bottom: 20px;
}

.mode-tabs :deep(.el-tabs__header) {
  margin-bottom: 24px;
}

.mode-tabs :deep(.el-tabs__nav-wrap::after) {
  background-color: #e4e7ed;
}

.mode-tabs :deep(.el-tabs__item) {
  font-size: 16px;
  font-weight: 500;
  color: #909399;
}

.mode-tabs :deep(.el-tabs__item.is-active) {
  color: #409eff;
}

.mode-tabs :deep(.el-tabs__active-bar) {
  background-color: #409eff;
}

.form-hint {
  display: block;
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
}

:deep(.el-divider__text) {
  color: #909399;
  font-size: 13px;
}
</style>