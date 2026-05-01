<template>
  <div class="finance-stats-container">
    <div class="page-header">
      <h2 class="page-title">经费统计分析</h2>
      <div class="header-actions">
        <el-select v-model="selectedYear" placeholder="选择年份" style="width: 150px" @change="handleYearChange">
          <el-option v-for="year in availableYears" :key="year" :label="year + '年'" :value="year" />
        </el-select>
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
              <div class="stats-value">¥{{ summaryStats.total_income.toLocaleString() }}</div>
              <div class="stats-label">本年总收入</div>
              <div class="stats-compare">
                <span v-if="incomeCompare > 0" class="positive">
                  <el-icon><CaretTop /></el-icon>
                  {{ incomeCompare.toFixed(1) }}% 同比
                </span>
                <span v-else-if="incomeCompare < 0" class="negative">
                  <el-icon><CaretBottom /></el-icon>
                  {{ Math.abs(incomeCompare).toFixed(1) }}% 同比
                </span>
                <span v-else class="neutral">
                  持平
                </span>
              </div>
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
              <div class="stats-value">¥{{ summaryStats.total_expense.toLocaleString() }}</div>
              <div class="stats-label">本年总支出</div>
              <div class="stats-compare">
                <span v-if="expenseCompare > 0" class="negative">
                  <el-icon><CaretTop /></el-icon>
                  {{ expenseCompare.toFixed(1) }}% 同比
                </span>
                <span v-else-if="expenseCompare < 0" class="positive">
                  <el-icon><CaretBottom /></el-icon>
                  {{ Math.abs(expenseCompare).toFixed(1) }}% 同比
                </span>
                <span v-else class="neutral">
                  持平
                </span>
              </div>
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
              <div class="stats-value" :class="summaryStats.net_balance >= 0 ? 'positive' : 'negative'">
                ¥{{ summaryStats.net_balance.toLocaleString() }}
              </div>
              <div class="stats-label">当前余额</div>
              <div class="stats-compare">
                <span :class="summaryStats.net_balance >= 0 ? 'positive' : 'negative'">
                  {{ summaryStats.net_balance >= 0 ? '盈余' : '亏损' }}
                </span>
              </div>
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
              <div class="stats-value">{{ summaryStats.total_records }}</div>
              <div class="stats-label">本年记录数</div>
              <div class="stats-compare">
                <span>收入: {{ summaryStats.income_count }} 笔</span>
              </div>
              <div class="stats-compare">
                <span>支出: {{ summaryStats.expense_count }} 笔</span>
              </div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20">
      <el-col :span="14">
        <el-card class="chart-card">
          <template #header>
            <div class="card-header">
              <span>月度收支趋势</span>
              <el-select v-model="chartType" placeholder="图表类型" style="width: 120px; margin-left: 10px">
                <el-option label="柱状图" value="bar" />
                <el-option label="折线图" value="line" />
              </el-select>
            </div>
          </template>
          <div ref="monthlyChartRef" class="chart-container"></div>
        </el-card>
      </el-col>
      <el-col :span="10">
        <el-card class="chart-card">
          <template #header>
            <div class="card-header">
              <span>收支类别分布</span>
              <el-radio-group v-model="pieChartType" style="margin-left: 10px">
                <el-radio-button value="income">收入</el-radio-button>
                <el-radio-button value="expense">支出</el-radio-button>
              </el-radio-group>
            </div>
          </template>
          <div ref="pieChartRef" class="chart-container pie-chart"></div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :span="24">
        <el-card class="table-card">
          <template #header>
            <span>月度收支明细</span>
          </template>
          <el-table :data="monthlyData" stripe>
            <el-table-column prop="month" label="月份" width="100" align="center">
              <template #default="scope">
                {{ scope.row.month?.split('-')[1] }}月
              </template>
            </el-table-column>
            <el-table-column prop="total_income" label="收入">
              <template #default="scope">
                <span class="income-text">+¥{{ scope.row.total_income.toLocaleString() }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="total_expense" label="支出">
              <template #default="scope">
                <span class="expense-text">-¥{{ scope.row.total_expense.toLocaleString() }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="net_balance" label="净额">
              <template #default="scope">
                <span :class="scope.row.net_balance >= 0 ? 'positive' : 'negative'">
                  ¥{{ scope.row.net_balance.toLocaleString() }}
                </span>
              </template>
            </el-table-column>
            <el-table-column prop="record_count" label="记录数" align="center" width="100" />
            <el-table-column label="趋势" width="200">
              <template #default="scope">
                <div class="trend-bar">
                  <div
                    class="income-bar"
                    :style="{ width: getBarWidth(scope.row.total_income, 'income') + '%' }"
                  ></div>
                  <div
                    class="expense-bar"
                    :style="{ width: getBarWidth(scope.row.total_expense, 'expense') + '%' }"
                  ></div>
                </div>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :span="12">
        <el-card class="table-card">
          <template #header>
            <span>收入类别统计</span>
          </template>
          <el-table :data="incomeCategoryStats" stripe>
            <el-table-column prop="category_name" label="类别" />
            <el-table-column prop="total_amount" label="金额">
              <template #default="scope">
                <span class="income-text">+¥{{ scope.row.total_amount.toLocaleString() }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="record_count" label="记录数" align="center" />
            <el-table-column label="占比" width="150">
              <template #default="scope">
                <el-progress
                  :percentage="getPercentage(scope.row.total_amount, totalIncome)"
                  :color="categoryColors.income[scope.$index % categoryColors.income.length]"
                  :stroke-width="16"
                />
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card class="table-card">
          <template #header>
            <span>支出类别统计</span>
          </template>
          <el-table :data="expenseCategoryStats" stripe>
            <el-table-column prop="category_name" label="类别" />
            <el-table-column prop="total_amount" label="金额">
              <template #default="scope">
                <span class="expense-text">-¥{{ scope.row.total_amount.toLocaleString() }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="record_count" label="记录数" align="center" />
            <el-table-column label="占比" width="150">
              <template #default="scope">
                <el-progress
                  :percentage="getPercentage(scope.row.total_amount, totalExpense)"
                  :color="categoryColors.expense[scope.$index % categoryColors.expense.length]"
                  :stroke-width="16"
                />
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted, onUnmounted, watch, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import {
  TrendCharts, Wallet, Money, Document, CaretTop, CaretBottom
} from '@element-plus/icons-vue'
import { financeRecordApi, financeCategoryApi } from '../../api'
import type {
  FinanceStats, FinanceMonthlyStats, FinanceCategoryStats, FinanceCategory
} from '../../types'
import * as echarts from 'echarts'

const monthlyChartRef = ref<HTMLElement | null>(null)
const pieChartRef = ref<HTMLElement | null>(null)
let monthlyChart: echarts.ECharts | null = null
let pieChart: echarts.ECharts | null = null

const selectedYear = ref(new Date().getFullYear())
const chartType = ref<'bar' | 'line'>('bar')
const pieChartType = ref<'income' | 'expense'>('expense')

const availableYears = ref<number[]>([])
const categories = ref<FinanceCategory[]>([])

const summaryStats = ref<FinanceStats>({
  total_income: 0,
  total_expense: 0,
  net_balance: 0,
  total_records: 0,
  income_count: 0,
  expense_count: 0
})

const monthlyData = ref<FinanceMonthlyStats[]>([])
const categoryStats = ref<FinanceCategoryStats[]>([])

const incomeCompare = ref(0)
const expenseCompare = ref(0)

const categoryColors = {
  income: ['#67c23a', '#95d475', '#b3e19d', '#d1edc5'],
  expense: ['#f56c6c', '#f89898', '#fbb6b6', '#fdd4d4']
}

const incomeCategoryStats = computed(() => {
  return categoryStats.value.filter(s => s.type === 'income')
})

const expenseCategoryStats = computed(() => {
  return categoryStats.value.filter(s => s.type === 'expense')
})

const totalIncome = computed(() => {
  return incomeCategoryStats.value.reduce((sum, s) => sum + s.total_amount, 0)
})

const totalExpense = computed(() => {
  return expenseCategoryStats.value.reduce((sum, s) => sum + s.total_amount, 0)
})

const maxIncome = computed(() => {
  return Math.max(...monthlyData.value.map(d => d.total_income), 0)
})

const maxExpense = computed(() => {
  return Math.max(...monthlyData.value.map(d => d.total_expense), 0)
})

const maxValue = computed(() => {
  return Math.max(maxIncome.value, maxExpense.value)
})

const getBarWidth = (value: number, type: 'income' | 'expense') => {
  if (maxValue.value === 0) return 0
  return (value / maxValue.value) * 50
}

const getPercentage = (value: number, total: number) => {
  if (total === 0) return 0
  return Math.round((value / total) * 100)
}

const fetchCategories = async () => {
  try {
    const response = await financeCategoryApi.getCategories({ is_active: true })
    categories.value = response.data
  } catch (error) {
    console.error('获取类别列表失败')
  }
}

const fetchSummaryStats = async () => {
  try {
    const startOfYear = `${selectedYear.value}-01-01`
    const endOfYear = `${selectedYear.value}-12-31`
    
    const response = await financeRecordApi.getStatsSummary({
      date_from: startOfYear,
      date_to: endOfYear
    })
    summaryStats.value = response.data
  } catch (error) {
    ElMessage.error('获取汇总统计失败')
  }
}

const fetchMonthlyStats = async () => {
  try {
    const response = await financeRecordApi.getStatsMonthly({ year: selectedYear.value })
    monthlyData.value = response.data
  } catch (error) {
    ElMessage.error('获取月度统计失败')
  }
}

const fetchCategoryStats = async () => {
  try {
    const startOfYear = `${selectedYear.value}-01-01`
    const endOfYear = `${selectedYear.value}-12-31`
    
    const response = await financeRecordApi.getStatsByCategory({
      date_from: startOfYear,
      date_to: endOfYear
    })
    categoryStats.value = response.data
  } catch (error) {
    ElMessage.error('获取类别统计失败')
  }
}

const initMonthlyChart = () => {
  if (!monthlyChartRef.value) return

  monthlyChart = echarts.init(monthlyChartRef.value)

  const months = ['1月', '2月', '3月', '4月', '5月', '6月', '7月', '8月', '9月', '10月', '11月', '12月']
  const incomeData = new Array(12).fill(0)
  const expenseData = new Array(12).fill(0)

  monthlyData.value.forEach(item => {
    const month = parseInt(item.month.split('-')[1]) - 1
    incomeData[month] = item.total_income
    expenseData[month] = item.total_expense
  })

  const option: echarts.EChartsOption = {
    tooltip: {
      trigger: 'axis',
      formatter: (params: any) => {
        let result = params[0].axisValue + '<br/>'
        params.forEach((item: any) => {
          result += `${item.marker}${item.seriesName}: ¥${item.value.toLocaleString()}<br/>`
        })
        return result
      }
    },
    legend: {
      data: ['收入', '支出'],
      top: 0
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      top: '15%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: months,
      axisLine: {
        lineStyle: { color: '#dcdfe6' }
      },
      axisLabel: {
        color: '#909399'
      }
    },
    yAxis: {
      type: 'value',
      axisLine: {
        lineStyle: { color: '#dcdfe6' }
      },
      axisLabel: {
        color: '#909399',
        formatter: (value: number) => {
          if (value >= 10000) {
            return (value / 10000).toFixed(0) + '万'
          }
          return value.toString()
        }
      }
    },
    series: [
      {
        name: '收入',
        type: chartType.value,
        data: incomeData,
        itemStyle: {
          color: '#67c23a'
        },
        barWidth: '30%'
      },
      {
        name: '支出',
        type: chartType.value,
        data: expenseData,
        itemStyle: {
          color: '#f56c6c'
        },
        barWidth: '30%'
      }
    ]
  }

  monthlyChart.setOption(option)
}

const initPieChart = () => {
  if (!pieChartRef.value) return

  pieChart = echarts.init(pieChartRef.value)

  const data = pieChartType.value === 'income'
    ? incomeCategoryStats.value
    : expenseCategoryStats.value

  const colors = pieChartType.value === 'income'
    ? categoryColors.income
    : categoryColors.expense

  const pieData = data.map((item, index) => ({
    name: item.category_name,
    value: item.total_amount,
    itemStyle: {
      color: colors[index % colors.length]
    }
  }))

  const option: echarts.EChartsOption = {
    tooltip: {
      trigger: 'item',
      formatter: (params: any) => {
        return `${params.name}: ¥${params.value.toLocaleString()}<br/>占比: ${params.percent}%`
      }
    },
    legend: {
      orient: 'vertical',
      right: '5%',
      top: 'center'
    },
    series: [
      {
        name: pieChartType.value === 'income' ? '收入' : '支出',
        type: 'pie',
        radius: ['40%', '70%'],
        center: ['35%', '50%'],
        avoidLabelOverlap: false,
        itemStyle: {
          borderRadius: 10,
          borderColor: '#fff',
          borderWidth: 2
        },
        label: {
          show: false
        },
        emphasis: {
          label: {
            show: true,
            fontSize: 16,
            fontWeight: 'bold'
          }
        },
        data: pieData
      }
    ]
  }

  pieChart.setOption(option)
}

const handleYearChange = () => {
  fetchSummaryStats()
  fetchMonthlyStats()
  fetchCategoryStats()
}

const handleResize = () => {
  monthlyChart?.resize()
  pieChart?.resize()
}

watch(chartType, () => {
  nextTick(() => {
    initMonthlyChart()
  })
})

watch(pieChartType, () => {
  nextTick(() => {
    initPieChart()
  })
})

watch(monthlyData, () => {
  nextTick(() => {
    initMonthlyChart()
  })
})

watch(categoryStats, () => {
  nextTick(() => {
    initPieChart()
  })
})

onMounted(() => {
  const currentYear = new Date().getFullYear()
  availableYears.value = [currentYear, currentYear - 1, currentYear - 2]

  fetchCategories()
  fetchSummaryStats()
  fetchMonthlyStats()
  fetchCategoryStats()

  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  monthlyChart?.dispose()
  pieChart?.dispose()
  window.removeEventListener('resize', handleResize)
})
</script>

<style scoped>
.finance-stats-container {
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
  align-items: center;
}

.card-header {
  display: flex;
  align-items: center;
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

.stats-compare {
  font-size: 12px;
  margin-top: 4px;
}

.stats-compare .positive {
  color: #67c23a;
}

.stats-compare .negative {
  color: #f56c6c;
}

.stats-compare .neutral {
  color: #909399;
}

.chart-card {
  border-radius: 12px;
  border: none;
}

.chart-container {
  height: 350px;
  width: 100%;
}

.pie-chart {
  height: 300px;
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

.trend-bar {
  display: flex;
  height: 16px;
  align-items: center;
  gap: 4px;
}

.income-bar {
  height: 12px;
  background: #67c23a;
  border-radius: 2px;
  min-width: 2px;
}

.expense-bar {
  height: 12px;
  background: #f56c6c;
  border-radius: 2px;
  min-width: 2px;
}
</style>
