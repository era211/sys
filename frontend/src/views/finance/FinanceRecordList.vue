<template>
  <div class="finance-record-container">
    <div class="page-header">
      <h2 class="page-title">经费记录管理</h2>
      <div class="header-actions">
        <el-button v-if="canExportRecord" type="success" @click="handleExport">
          <el-icon><Download /></el-icon>
          导出数据
        </el-button>
        <el-button v-if="canCreateRecord" type="primary" @click="handleAdd">
          <el-icon><Plus /></el-icon>
          新增记录
        </el-button>
      </div>
    </div>

    <el-row :gutter="20" class="stats-row">
      <el-col :span="6">
        <el-card class="stats-card income-card">
          <div class="stats-content">
            <div class="stats-icon income-icon">
              <el-icon><TrendCharts /></el-icon>
            </div>
            <div class="stats-info">
              <div class="stats-value">¥{{ stats.total_income.toLocaleString() }}</div>
              <div class="stats-label">总收入</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stats-card expense-card">
          <div class="stats-content">
            <div class="stats-icon expense-icon">
              <el-icon><Wallet /></el-icon>
            </div>
            <div class="stats-info">
              <div class="stats-value">¥{{ stats.total_expense.toLocaleString() }}</div>
              <div class="stats-label">总支出</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stats-card balance-card">
          <div class="stats-content">
            <div class="stats-icon balance-icon">
              <el-icon><Money /></el-icon>
            </div>
            <div class="stats-info">
              <div class="stats-value" :class="stats.net_balance >= 0 ? 'positive' : 'negative'">
                ¥{{ stats.net_balance.toLocaleString() }}
              </div>
              <div class="stats-label">当前余额</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stats-card count-card">
          <div class="stats-content">
            <div class="stats-icon count-icon">
              <el-icon><Document /></el-icon>
            </div>
            <div class="stats-info">
              <div class="stats-value">{{ stats.total_records }}</div>
              <div class="stats-label">记录总数</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-card class="filter-card">
      <el-form :inline="true" :model="queryParams">
        <el-form-item label="记录类型">
          <el-select v-model="queryParams.type" placeholder="全部类型" clearable>
            <el-option label="收入" value="income" />
            <el-option label="支出" value="expense" />
          </el-select>
        </el-form-item>
        <el-form-item label="类别">
          <el-select v-model="queryParams.category_id" placeholder="全部类别" clearable filterable>
            <el-option
              v-for="cat in categories"
              :key="cat.id"
              :label="cat.name"
              :value="cat.id"
            />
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
      <el-table v-loading="loading" :data="recordList" stripe>
        <el-table-column prop="record_no" label="记录编号" width="150" />
        <el-table-column prop="type" label="类型" width="80" align="center">
          <template #default="scope">
            <el-tag :type="scope.row.type === 'income' ? 'success' : 'danger'" size="small">
              {{ scope.row.type === 'income' ? '收入' : '支出' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="amount" label="金额" width="120">
          <template #default="scope">
            <span :class="scope.row.type === 'income' ? 'income-text' : 'expense-text'">
              {{ scope.row.type === 'income' ? '+' : '-' }}¥{{ scope.row.amount.toLocaleString() }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="balance" label="余额" width="120">
          <template #default="scope">
            <span :class="scope.row.balance >= 0 ? 'positive' : 'negative'">
              ¥{{ scope.row.balance.toLocaleString() }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="category" label="类别" width="120">
          <template #default="scope">
            {{ scope.row.category?.name || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="date" label="日期" width="110" />
        <el-table-column prop="description" label="描述" min-width="150" show-overflow-tooltip />
        <el-table-column prop="operator" label="经办人" width="100" />
        <el-table-column label="操作" width="200" fixed="right" align="center">
          <template #default="scope">
            <el-button type="primary" link @click="handleView(scope.row)">详情</el-button>
            <el-button v-if="canEditRecord" type="primary" link @click="handleEdit(scope.row)">编辑</el-button>
            <el-button v-if="canDeleteRecord" type="danger" link @click="handleDelete(scope.row)">删除</el-button>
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

    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑经费记录' : '新增经费记录'" width="700px">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="记录类型" prop="type">
              <el-radio-group v-model="form.type">
                <el-radio value="income">收入</el-radio>
                <el-radio value="expense">支出</el-radio>
              </el-radio-group>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="金额" prop="amount">
              <el-input-number v-model="form.amount" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="类别" prop="category_id">
              <el-select 
                v-model="form.category_id" 
                placeholder="请选择类别" 
                style="width: 100%" 
                filterable
                :disabled="categories.length === 0"
              >
                <el-option
                  v-for="cat in filteredCategories"
                  :key="cat.id"
                  :label="cat.name"
                  :value="cat.id"
                />
              </el-select>
              <div v-if="categories.length === 0" class="category-tip">
                <el-icon style="margin-right: 4px;"><Warning /></el-icon>
                暂无类别数据，请先
                <router-link to="/finance-categories" style="color: #409eff;">管理类别</router-link>
                或
                <el-button type="primary" link size="small" @click="handleInitCategories">初始化默认类别</el-button>
              </div>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="日期" prop="date">
              <el-date-picker
                v-model="form.date"
                type="date"
                placeholder="请选择日期"
                value-format="YYYY-MM-DD"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="经办人" prop="operator">
              <el-input v-model="form.operator" placeholder="请输入经办人" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="支付方式" prop="payment_method">
              <el-select v-model="form.payment_method" placeholder="请选择支付方式" clearable style="width: 100%">
                <el-option label="现金" value="cash" />
                <el-option label="银行转账" value="bank" />
                <el-option label="支付宝" value="alipay" />
                <el-option label="微信" value="wechat" />
                <el-option label="其他" value="other" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="描述" prop="description">
          <el-input v-model="form.description" type="textarea" :rows="2" placeholder="请输入描述" />
        </el-form-item>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="发票号" prop="invoice_no">
              <el-input v-model="form.invoice_no" placeholder="请输入发票号" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="备注" prop="remark">
              <el-input v-model="form.remark" placeholder="请输入备注" />
            </el-form-item>
          </el-col>
        </el-row>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" :loading="submitLoading" @click="handleSubmit">确定</el-button>
        </span>
      </template>
    </el-dialog>

    <el-dialog v-model="detailVisible" title="经费记录详情" width="600px">
      <el-descriptions :column="2" border v-if="currentRecord">
        <el-descriptions-item label="记录编号">{{ currentRecord.record_no }}</el-descriptions-item>
        <el-descriptions-item label="类型">
          <el-tag :type="currentRecord.type === 'income' ? 'success' : 'danger'">
            {{ currentRecord.type === 'income' ? '收入' : '支出' }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="金额">
          <span :class="currentRecord.type === 'income' ? 'income-text' : 'expense-text'">
            {{ currentRecord.type === 'income' ? '+' : '-' }}¥{{ currentRecord.amount.toLocaleString() }}
          </span>
        </el-descriptions-item>
        <el-descriptions-item label="余额">
          <span :class="currentRecord.balance >= 0 ? 'positive' : 'negative'">
            ¥{{ currentRecord.balance.toLocaleString() }}
          </span>
        </el-descriptions-item>
        <el-descriptions-item label="类别">{{ currentRecord.category?.name || '-' }}</el-descriptions-item>
        <el-descriptions-item label="日期">{{ currentRecord.date }}</el-descriptions-item>
        <el-descriptions-item label="经办人">{{ currentRecord.operator || '-' }}</el-descriptions-item>
        <el-descriptions-item label="支付方式">{{ getPaymentMethodText(currentRecord.payment_method) }}</el-descriptions-item>
        <el-descriptions-item label="发票号">{{ currentRecord.invoice_no || '-' }}</el-descriptions-item>
        <el-descriptions-item label="创建人">{{ currentRecord.user?.name || '-' }}</el-descriptions-item>
        <el-descriptions-item label="描述" :span="2">{{ currentRecord.description || '-' }}</el-descriptions-item>
        <el-descriptions-item label="备注" :span="2">{{ currentRecord.remark || '-' }}</el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { ElMessage, ElMessageBox, type FormInstance, type FormRules } from 'element-plus'
import {
  Plus, Search, Download, TrendCharts, Wallet, Money, Document, Warning
} from '@element-plus/icons-vue'
import { useUserStore } from '../../stores'
import { financeRecordApi, financeCategoryApi } from '../../api'
import type { FinanceRecord, FinanceCategory, FinanceStats } from '../../types'
import * as permissionUtils from '../../utils/permissions'

const userStore = useUserStore()

const canCreateRecord = computed(() => 
  userStore.userInfo?.role 
    ? permissionUtils.canCreate(userStore.userInfo.role, permissionUtils.Module.FINANCE) 
    : false
)
const canEditRecord = computed(() => 
  userStore.userInfo?.role 
    ? permissionUtils.canEdit(userStore.userInfo.role, permissionUtils.Module.FINANCE) 
    : false
)
const canDeleteRecord = computed(() => 
  userStore.userInfo?.role 
    ? permissionUtils.canDelete(userStore.userInfo.role, permissionUtils.Module.FINANCE) 
    : false
)
const canExportRecord = computed(() => 
  userStore.userInfo?.role 
    ? permissionUtils.canExport(userStore.userInfo.role, permissionUtils.Module.FINANCE) 
    : false
)

const loading = ref(false)
const submitLoading = ref(false)
const dialogVisible = ref(false)
const detailVisible = ref(false)
const isEdit = ref(false)
const formRef = ref<FormInstance>()
const recordList = ref<FinanceRecord[]>([])
const categories = ref<FinanceCategory[]>([])
const total = ref(0)
const editId = ref<number | null>(null)
const currentRecord = ref<FinanceRecord | null>(null)
const dateRange = ref<string[]>([])

const stats = ref<FinanceStats>({
  total_income: 0,
  total_expense: 0,
  net_balance: 0,
  total_records: 0,
  income_count: 0,
  expense_count: 0
})

const queryParams = reactive({
  page: 1,
  limit: 10,
  type: '',
  category_id: null as number | null,
  date_from: '',
  date_to: '',
  sort_by: 'date',
  sort_order: 'desc'
})

const form = reactive({
  type: 'income' as 'income' | 'expense',
  amount: 0,
  category_id: null as number | null,
  date: new Date().toISOString().split('T')[0],
  description: '',
  operator: '',
  payment_method: '',
  invoice_no: '',
  remark: '',
  laboratory_id: null as number | null
})

const rules: FormRules = {
  type: [{ required: true, message: '请选择记录类型', trigger: 'change' }],
  amount: [{ required: true, message: '请输入金额', trigger: 'blur' }],
  category_id: [{ required: true, message: '请选择类别', trigger: 'change' }],
  date: [{ required: true, message: '请选择日期', trigger: 'change' }]
}

const filteredCategories = computed(() => {
  if (!form.type) return categories.value
  return categories.value.filter(cat => cat.type === form.type)
})

watch(dateRange, (newVal) => {
  if (newVal && newVal.length === 2) {
    queryParams.date_from = newVal[0]
    queryParams.date_to = newVal[1]
  } else {
    queryParams.date_from = ''
    queryParams.date_to = ''
  }
})

const getPaymentMethodText = (method?: string) => {
  const map: Record<string, string> = {
    cash: '现金',
    bank: '银行转账',
    alipay: '支付宝',
    wechat: '微信',
    other: '其他'
  }
  return map[method || ''] || '-'
}

const fetchCategories = async () => {
  try {
    const response = await financeCategoryApi.getCategories({ is_active: true })
    categories.value = response.data
  } catch (error) {
    ElMessage.error('获取类别列表失败')
  }
}

const handleInitCategories = async () => {
  try {
    await financeCategoryApi.initDefaultCategories()
    ElMessage.success('初始化默认类别成功')
    fetchCategories()
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '初始化失败')
  }
}

const fetchStats = async () => {
  try {
    const params: any = {}
    if (queryParams.date_from) params.date_from = queryParams.date_from
    if (queryParams.date_to) params.date_to = queryParams.date_to
    if (queryParams.category_id) params.category_id = queryParams.category_id

    const response = await financeRecordApi.getStatsSummary(params)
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
    if (queryParams.type) params.type = queryParams.type
    if (queryParams.category_id) params.category_id = queryParams.category_id
    if (queryParams.date_from) params.date_from = queryParams.date_from
    if (queryParams.date_to) params.date_to = queryParams.date_to

    const response = await financeRecordApi.getRecords(params)
    recordList.value = response.data
    total.value = response.data.length
  } catch (error) {
    ElMessage.error('获取记录列表失败')
  } finally {
    loading.value = false
  }
}

const resetQuery = () => {
  queryParams.type = ''
  queryParams.category_id = null
  queryParams.date_from = ''
  queryParams.date_to = ''
  queryParams.page = 1
  dateRange.value = []
  fetchData()
  fetchStats()
}

const handleAdd = () => {
  isEdit.value = false
  editId.value = null
  Object.assign(form, {
    type: 'income' as const,
    amount: 0,
    category_id: null,
    date: new Date().toISOString().split('T')[0],
    description: '',
    operator: '',
    payment_method: '',
    invoice_no: '',
    remark: '',
    laboratory_id: null
  })
  dialogVisible.value = true
}

const handleEdit = (row: FinanceRecord) => {
  isEdit.value = true
  editId.value = row.id
  Object.assign(form, {
    type: row.type,
    amount: row.amount,
    category_id: row.category_id,
    date: row.date,
    description: row.description || '',
    operator: row.operator || '',
    payment_method: row.payment_method || '',
    invoice_no: row.invoice_no || '',
    remark: row.remark || '',
    laboratory_id: row.laboratory_id || null
  })
  dialogVisible.value = true
}

const handleView = (row: FinanceRecord) => {
  currentRecord.value = row
  detailVisible.value = true
}

const handleDelete = (row: FinanceRecord) => {
  ElMessageBox.confirm('确定要删除这条记录吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await financeRecordApi.deleteRecord(row.id)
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
          await financeRecordApi.updateRecord(editId.value, form)
          ElMessage.success('更新成功')
        } else {
          await financeRecordApi.createRecord(form)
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

const handleExport = () => {
  ElMessage.info('导出功能开发中...')
}

onMounted(() => {
  fetchCategories()
  fetchData()
  fetchStats()
})
</script>

<style scoped>
.finance-record-container {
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

.income-icon {
  background: linear-gradient(135deg, #67c23a, #95d475);
  color: #fff;
}

.expense-icon {
  background: linear-gradient(135deg, #f56c6c, #f89898);
  color: #fff;
}

.balance-icon {
  background: linear-gradient(135deg, #409eff, #79bbff);
  color: #fff;
}

.count-icon {
  background: linear-gradient(135deg, #e6a23c, #f0c78a);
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

.stats-value.positive {
  color: #67c23a;
}

.stats-value.negative {
  color: #f56c6c;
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

.income-text {
  color: #67c23a;
  font-weight: 600;
}

.expense-text {
  color: #f56c6c;
  font-weight: 600;
}

.positive {
  color: #67c23a;
}

.negative {
  color: #f56c6c;
}

.pagination-container {
  display: flex;
  justify-content: flex-end;
  padding-top: 20px;
}

.category-tip {
  display: flex;
  align-items: center;
  font-size: 12px;
  color: #e6a23c;
  margin-top: 4px;
}

.category-tip a {
  margin-left: 2px;
  margin-right: 2px;
}
</style>
