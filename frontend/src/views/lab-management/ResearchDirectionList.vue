<template>
  <div class="direction-list-container">
    <div class="page-header">
      <h2 class="page-title">研究方向管理</h2>
      <el-button type="primary" @click="handleAdd">
        <el-icon><Plus /></el-icon>
        新增方向
      </el-button>
    </div>

    <el-card class="table-card">
      <el-table
        v-loading="loading"
        :data="directionList"
        stripe
        style="width: 100%"
      >
        <el-table-column prop="id" label="ID" width="80" align="center" />
        <el-table-column prop="name" label="研究方向" width="250" />
        <el-table-column prop="name_en" label="英文名" width="250" />
        <el-table-column prop="icon" label="图标" width="100" align="center">
          <template #default="scope">
            <el-icon v-if="scope.row.icon" :size="24">
              <component :is="getIconComponent(scope.row.icon)" />
            </el-icon>
            <span v-else class="text-gray-400">-</span>
          </template>
        </el-table-column>
        <el-table-column prop="description" label="描述" min-width="300" show-overflow-tooltip />
        <el-table-column prop="key_technologies" label="关键技术" min-width="250" show-overflow-tooltip />
        <el-table-column prop="sort_order" label="排序" width="80" align="center" />
        <el-table-column label="操作" width="200" fixed="right" align="center">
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
      :title="isEdit ? '编辑研究方向' : '新增研究方向'"
      width="700px"
      :close-on-click-modal="false"
    >
      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-width="100px"
      >
        <el-form-item label="研究方向" prop="name">
          <el-input v-model="form.name" placeholder="请输入研究方向名称" />
        </el-form-item>
        
        <el-form-item label="英文名" prop="name_en">
          <el-input v-model="form.name_en" placeholder="请输入英文名" />
        </el-form-item>
        
        <el-form-item label="图标" prop="icon">
          <el-select v-model="form.icon" placeholder="请选择图标" clearable filterable style="width: 100%">
            <el-option
              v-for="option in iconOptions"
              :key="option.value"
              :label="option.label"
              :value="option.value"
            >
              <div class="icon-option">
                <el-icon :size="20" class="mr-2">
                  <component :is="option.component" />
                </el-icon>
                <span>{{ option.label }}</span>
              </div>
            </el-option>
          </el-select>
          <div class="form-tip">选择一个图标用于研究方向展示</div>
        </el-form-item>
        
        <el-form-item label="描述" prop="description">
          <el-input
            v-model="form.description"
            type="textarea"
            :rows="3"
            placeholder="请输入研究方向描述"
          />
        </el-form-item>
        
        <el-form-item label="关键技术" prop="key_technologies">
          <el-input
            v-model="form.key_technologies"
            type="textarea"
            :rows="2"
            placeholder="请输入关键技术，用逗号分隔"
          />
        </el-form-item>
        
        <el-form-item label="应用场景" prop="applications">
          <el-input
            v-model="form.applications"
            type="textarea"
            :rows="2"
            placeholder="请输入应用场景，用逗号分隔"
          />
        </el-form-item>
        
        <el-form-item label="排序" prop="sort_order">
          <el-input-number v-model="form.sort_order" :min="0" :max="999" />
        </el-form-item>
      </el-form>
      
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
      title="研究方向详情"
      width="600px"
    >
      <div v-if="selectedDirection" class="direction-detail">
        <el-descriptions :column="1" border>
          <el-descriptions-item label="研究方向">{{ selectedDirection.name }}</el-descriptions-item>
          <el-descriptions-item label="英文名">{{ selectedDirection.name_en || '-' }}</el-descriptions-item>
          <el-descriptions-item label="图标">{{ selectedDirection.icon || '-' }}</el-descriptions-item>
          <el-descriptions-item label="排序">{{ selectedDirection.sort_order }}</el-descriptions-item>
        </el-descriptions>
        
        <el-divider content-position="left">描述</el-divider>
        <div class="detail-content">
          {{ selectedDirection.description || '暂无' }}
        </div>
        
        <el-divider content-position="left">关键技术</el-divider>
        <div class="detail-content">
          <el-tag v-for="(tech, index) in selectedDirection.key_technologies?.split(',')" :key="index" class="tech-tag">
            {{ tech.trim() }}
          </el-tag>
        </div>
        
        <el-divider content-position="left">应用场景</el-divider>
        <div class="detail-content">
          <el-tag v-for="(app, index) in selectedDirection.applications?.split(',')" :key="index" type="success" class="tech-tag">
            {{ app.trim() }}
          </el-tag>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, markRaw } from 'vue'
import { ElMessage, ElMessageBox, type FormInstance, type FormRules } from 'element-plus'
import { 
  Plus, Picture, Document, DataLine, Connection, 
  Setting, Tools, DataAnalysis, Monitor, VideoCamera,
  Microphone, Headset, ChatDotRound, Collection,
  FolderOpened, Aim, Box, Coin, Location,
  Calendar, DataBoard, TrendCharts, OfficeBuilding,
  Wallet, Goods, Sell, ShoppingCart, Platform,
  Refresh, Search, ZoomIn, MagicStick,
  Lightbulb, Promotion, Medal, Trophy, Star,
  User, Users, CircleCheck, Warning, WarningFilled
} from '@element-plus/icons-vue'
import { researchDirectionApi } from '../../api'
import type { ResearchDirection } from '../../types'

const iconOptions = ref([
  { value: 'Picture', label: '图片', component: markRaw(Picture) },
  { value: 'Document', label: '文档', component: markRaw(Document) },
  { value: 'DataLine', label: '数据折线', component: markRaw(DataLine) },
  { value: 'DataAnalysis', label: '数据分析', component: markRaw(DataAnalysis) },
  { value: 'TrendCharts', label: '趋势图表', component: markRaw(TrendCharts) },
  { value: 'DataBoard', label: '数据看板', component: markRaw(DataBoard) },
  { value: 'Setting', label: '设置', component: markRaw(Setting) },
  { value: 'Tools', label: '工具', component: markRaw(Tools) },
  { value: 'Aim', label: '目标', component: markRaw(Aim) },
  { value: 'Connection', label: '连接', component: markRaw(Connection) },
  { value: 'Monitor', label: '监控', component: markRaw(Monitor) },
  { value: 'VideoCamera', label: '摄像头', component: markRaw(VideoCamera) },
  { value: 'Microphone', label: '麦克风', component: markRaw(Microphone) },
  { value: 'Headset', label: '耳机', component: markRaw(Headset) },
  { value: 'ChatDotRound', label: '聊天', component: markRaw(ChatDotRound) },
  { value: 'Collection', label: '收藏', component: markRaw(Collection) },
  { value: 'FolderOpened', label: '文件夹', component: markRaw(FolderOpened) },
  { value: 'Box', label: '盒子', component: markRaw(Box) },
  { value: 'Coin', label: '金币', component: markRaw(Coin) },
  { value: 'Wallet', label: '钱包', component: markRaw(Wallet) },
  { value: 'Goods', label: '商品', component: markRaw(Goods) },
  { value: 'Sell', label: '销售', component: markRaw(Sell) },
  { value: 'ShoppingCart', label: '购物车', component: markRaw(ShoppingCart) },
  { value: 'Platform', label: '平台', component: markRaw(Platform) },
  { value: 'Location', label: '位置', component: markRaw(Location) },
  { value: 'Calendar', label: '日历', component: markRaw(Calendar) },
  { value: 'OfficeBuilding', label: '建筑', component: markRaw(OfficeBuilding) },
  { value: 'Lightbulb', label: '灯泡', component: markRaw(Lightbulb) },
  { value: 'Promotion', label: '促销', component: markRaw(Promotion) },
  { value: 'Medal', label: '奖牌', component: markRaw(Medal) },
  { value: 'Trophy', label: '奖杯', component: markRaw(Trophy) },
  { value: 'Star', label: '星星', component: markRaw(Star) },
  { value: 'MagicStick', label: '魔法棒', component: markRaw(MagicStick) },
  { value: 'User', label: '用户', component: markRaw(User) },
  { value: 'Users', label: '用户组', component: markRaw(Users) }
])

const iconMap = ref<Record<string, any>>({
  Picture, Document, DataLine, DataAnalysis, TrendCharts, DataBoard,
  Setting, Tools, Aim, Connection, Monitor, VideoCamera,
  Microphone, Headset, ChatDotRound, Collection, FolderOpened,
  Box, Coin, Wallet, Goods, Sell, ShoppingCart,
  Platform, Location, Calendar, OfficeBuilding, Lightbulb,
  Promotion, Medal, Trophy, Star, MagicStick, User, Users
})

const getIconComponent = (iconName: string) => {
  return iconMap.value[iconName] || MagicStick
}

const loading = ref(false)
const submitLoading = ref(false)
const dialogVisible = ref(false)
const viewDialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref<FormInstance>()
const directionList = ref<ResearchDirection[]>([])
const total = ref(0)
const editId = ref<number | null>(null)
const selectedDirection = ref<ResearchDirection | null>(null)

const queryParams = reactive({
  page: 1,
  limit: 10
})

const form = reactive({
  name: '',
  name_en: '',
  icon: '',
  description: '',
  key_technologies: '',
  applications: '',
  sort_order: 0
})

const rules: FormRules = {
  name: [{ required: true, message: '请输入研究方向名称', trigger: 'blur' }]
}

const fetchData = async () => {
  loading.value = true
  try {
    const params: any = {
      skip: (queryParams.page - 1) * queryParams.limit,
      limit: queryParams.limit
    }
    
    const response = await researchDirectionApi.getResearchDirections(params)
    directionList.value = response.data
    total.value = response.data.length
  } catch {
    ElMessage.error('获取研究方向列表失败')
    directionList.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

const resetForm = () => {
  Object.assign(form, {
    name: '',
    name_en: '',
    icon: '',
    description: '',
    key_technologies: '',
    applications: '',
    sort_order: 0
  })
}

const handleAdd = () => {
  isEdit.value = false
  editId.value = null
  resetForm()
  dialogVisible.value = true
}

const handleView = (row: ResearchDirection) => {
  selectedDirection.value = row
  viewDialogVisible.value = true
}

const handleEdit = (row: ResearchDirection) => {
  isEdit.value = true
  editId.value = row.id
  Object.assign(form, {
    name: row.name,
    name_en: row.name_en || '',
    icon: row.icon || '',
    description: row.description || '',
    key_technologies: row.key_technologies || '',
    applications: row.applications || '',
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
          name: form.name,
          name_en: form.name_en || undefined,
          icon: form.icon || undefined,
          description: form.description || undefined,
          key_technologies: form.key_technologies || undefined,
          applications: form.applications || undefined,
          sort_order: form.sort_order
        }
        
        if (isEdit.value && editId.value) {
          await researchDirectionApi.updateResearchDirection(editId.value, submitData)
          ElMessage.success('更新成功')
        } else {
          await researchDirectionApi.createResearchDirection(submitData)
          ElMessage.success('创建成功')
        }
        dialogVisible.value = false
        fetchData()
      } catch (error: any) {
        ElMessage.error(error.response?.data?.detail || '操作失败')
      } finally {
        submitLoading.value = false
      }
    }
  })
}

const handleDelete = (row: ResearchDirection) => {
  ElMessageBox.confirm(`确定要删除研究方向 "${row.name}" 吗？`, '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await researchDirectionApi.deleteResearchDirection(row.id)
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
.direction-list-container {
  max-width: 1400px;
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

.form-tip {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
}

.direction-detail {
  line-height: 1.8;
}

.detail-content {
  color: #606266;
  font-size: 14px;
}

.tech-tag {
  margin-right: 8px;
  margin-bottom: 4px;
}

.icon-option {
  display: flex;
  align-items: center;
  gap: 8px;
}

.text-gray-400 {
  color: #909399;
}

.mr-2 {
  margin-right: 8px;
}
</style>
