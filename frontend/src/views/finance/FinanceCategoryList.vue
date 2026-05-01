<template>
  <div class="finance-category-container">
    <div class="page-header">
      <h2 class="page-title">经费类别管理</h2>
      <div class="header-actions">
        <el-button type="warning" @click="handleInitDefault">
          <el-icon><MagicStick /></el-icon>
          初始化默认类别
        </el-button>
        <el-button type="primary" @click="handleAdd">
          <el-icon><Plus /></el-icon>
          新增类别
        </el-button>
      </div>
    </div>

    <el-row :gutter="20" v-if="categories.length === 0">
      <el-col :span="24">
        <el-card class="empty-card">
          <el-empty description="暂无类别数据">
            <el-button type="primary" @click="handleInitDefault">
              初始化默认类别
            </el-button>
          </el-empty>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" v-else>
      <el-col :span="12">
        <el-card class="category-card">
          <template #header>
            <div class="card-header">
              <span class="income-title">
                <el-icon><TrendCharts /></el-icon>
                收入类别
              </span>
              <el-button type="primary" link size="small" @click="handleAddByType('income')">
                <el-icon><Plus /></el-icon>
                新增
              </el-button>
            </div>
          </template>
          <el-table v-loading="loading" :data="incomeCategories" stripe>
            <el-table-column prop="name" label="类别名称" />
            <el-table-column prop="code" label="代码" width="120" />
            <el-table-column prop="sort_order" label="排序" width="80" align="center" />
            <el-table-column prop="is_active" label="状态" width="80" align="center">
              <template #default="scope">
                <el-tag :type="scope.row.is_active ? 'success' : 'info'" size="small">
                  {{ scope.row.is_active ? '启用' : '禁用' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="150" align="center">
              <template #default="scope">
                <el-button type="primary" link @click="handleEdit(scope.row)">编辑</el-button>
                <el-button type="danger" link @click="handleDelete(scope.row)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>

      <el-col :span="12">
        <el-card class="category-card">
          <template #header>
            <div class="card-header">
              <span class="expense-title">
                <el-icon><Wallet /></el-icon>
                支出类别
              </span>
              <el-button type="primary" link size="small" @click="handleAddByType('expense')">
                <el-icon><Plus /></el-icon>
                新增
              </el-button>
            </div>
          </template>
          <el-table v-loading="loading" :data="expenseCategories" stripe>
            <el-table-column prop="name" label="类别名称" />
            <el-table-column prop="code" label="代码" width="120" />
            <el-table-column prop="sort_order" label="排序" width="80" align="center" />
            <el-table-column prop="is_active" label="状态" width="80" align="center">
              <template #default="scope">
                <el-tag :type="scope.row.is_active ? 'success' : 'info'" size="small">
                  {{ scope.row.is_active ? '启用' : '禁用' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="150" align="center">
              <template #default="scope">
                <el-button type="primary" link @click="handleEdit(scope.row)">编辑</el-button>
                <el-button type="danger" link @click="handleDelete(scope.row)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>

    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑类别' : '新增类别'" width="500px">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="80px">
        <el-form-item label="类别类型" prop="type">
          <el-radio-group v-model="form.type" :disabled="isEdit">
            <el-radio value="income">收入</el-radio>
            <el-radio value="expense">支出</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="类别名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入类别名称" />
        </el-form-item>
        <el-form-item label="类别代码" prop="code">
          <el-input v-model="form.code" placeholder="请输入类别代码（如：INCOME_001）" />
          <div class="form-tip">
            建议格式：类型_序号，如 INCOME_001、EXPENSE_001
          </div>
        </el-form-item>
        <el-form-item label="排序" prop="sort_order">
          <el-input-number v-model="form.sort_order" :min="0" style="width: 100%" />
        </el-form-item>
        <el-form-item label="描述" prop="description">
          <el-input v-model="form.description" type="textarea" :rows="2" placeholder="请输入类别描述" />
        </el-form-item>
        <el-form-item label="状态" prop="is_active">
          <el-radio-group v-model="form.is_active">
            <el-radio :value="true">启用</el-radio>
            <el-radio :value="false">禁用</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" :loading="submitLoading" @click="handleSubmit">确定</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox, type FormInstance, type FormRules } from 'element-plus'
import {
  Plus, MagicStick, TrendCharts, Wallet
} from '@element-plus/icons-vue'
import { financeCategoryApi } from '../../api'
import type { FinanceCategory, FinanceCategoryCreate, FinanceCategoryUpdate } from '../../types'

const loading = ref(false)
const submitLoading = ref(false)
const dialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref<FormInstance>()
const categories = ref<FinanceCategory[]>([])
const editId = ref<number | null>(null)

const incomeCategories = computed(() => 
  categories.value.filter(cat => cat.type === 'income').sort((a, b) => a.sort_order - b.sort_order)
)

const expenseCategories = computed(() => 
  categories.value.filter(cat => cat.type === 'expense').sort((a, b) => a.sort_order - b.sort_order)
)

const form = reactive({
  type: 'income' as 'income' | 'expense',
  name: '',
  code: '',
  description: '',
  sort_order: 0,
  is_active: true
})

const rules: FormRules = {
  type: [{ required: true, message: '请选择类别类型', trigger: 'change' }],
  name: [{ required: true, message: '请输入类别名称', trigger: 'blur' }],
  code: [{ required: true, message: '请输入类别代码', trigger: 'blur' }]
}

const fetchCategories = async () => {
  loading.value = true
  try {
    const response = await financeCategoryApi.getCategories()
    categories.value = response.data
  } catch (error) {
    ElMessage.error('获取类别列表失败')
  } finally {
    loading.value = false
  }
}

const handleInitDefault = async () => {
  if (categories.value.length > 0) {
    ElMessageBox.confirm(
      '已存在类别数据，是否继续初始化？这不会覆盖现有数据。',
      '提示',
      {
        confirmButtonText: '确认',
        cancelButtonText: '取消',
        type: 'warning'
      }
    ).then(async () => {
      try {
        await financeCategoryApi.initDefaultCategories()
        ElMessage.success('初始化默认类别成功')
        fetchCategories()
      } catch (error: any) {
        ElMessage.error(error.response?.data?.detail || '初始化失败')
      }
    }).catch(() => {})
  } else {
    try {
      await financeCategoryApi.initDefaultCategories()
      ElMessage.success('初始化默认类别成功')
      fetchCategories()
    } catch (error: any) {
      ElMessage.error(error.response?.data?.detail || '初始化失败')
    }
  }
}

const handleAdd = () => {
  isEdit.value = false
  editId.value = null
  Object.assign(form, {
    type: 'income' as const,
    name: '',
    code: '',
    description: '',
    sort_order: 0,
    is_active: true
  })
  dialogVisible.value = true
}

const handleAddByType = (type: 'income' | 'expense') => {
  isEdit.value = false
  editId.value = null
  Object.assign(form, {
    type,
    name: '',
    code: type === 'income' ? 'INCOME_' : 'EXPENSE_',
    description: '',
    sort_order: 0,
    is_active: true
  })
  dialogVisible.value = true
}

const handleEdit = (row: FinanceCategory) => {
  isEdit.value = true
  editId.value = row.id
  Object.assign(form, {
    type: row.type as 'income' | 'expense',
    name: row.name,
    code: row.code,
    description: row.description || '',
    sort_order: row.sort_order,
    is_active: row.is_active
  })
  dialogVisible.value = true
}

const handleDelete = (row: FinanceCategory) => {
  ElMessageBox.confirm(
    `确定要删除类别"${row.name}"吗？`,
    '提示',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    }
  ).then(async () => {
    try {
      await financeCategoryApi.deleteCategory(row.id)
      ElMessage.success('删除成功')
      fetchCategories()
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
          const updateData: FinanceCategoryUpdate = {
            name: form.name,
            code: form.code,
            description: form.description,
            sort_order: form.sort_order,
            is_active: form.is_active
          }
          await financeCategoryApi.updateCategory(editId.value, updateData)
          ElMessage.success('更新成功')
        } else {
          const createData: FinanceCategoryCreate = {
            type: form.type,
            name: form.name,
            code: form.code,
            description: form.description,
            sort_order: form.sort_order,
            is_active: form.is_active
          }
          await financeCategoryApi.createCategory(createData)
          ElMessage.success('创建成功')
        }
        dialogVisible.value = false
        fetchCategories()
      } catch (error: any) {
        ElMessage.error(error.response?.data?.detail || '操作失败')
      } finally {
        submitLoading.value = false
      }
    }
  })
}

onMounted(() => {
  fetchCategories()
})
</script>

<style scoped>
.finance-category-container {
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

.empty-card {
  text-align: center;
  border-radius: 12px;
  border: none;
}

.category-card {
  border-radius: 12px;
  border: none;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.income-title {
  display: flex;
  align-items: center;
  gap: 6px;
  font-weight: 600;
  color: #67c23a;
}

.expense-title {
  display: flex;
  align-items: center;
  gap: 6px;
  font-weight: 600;
  color: #f56c6c;
}

.form-tip {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
}
</style>
