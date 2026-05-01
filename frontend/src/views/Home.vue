<template>
  <div class="home-container">
    <el-card class="header-card">
      <template #header>
        <div class="card-header">
          <span>实验室物品管理</span>
          <el-button type="primary" @click="showAddDialog">添加物品</el-button>
        </div>
      </template>
      
      <el-table :data="items" stripe style="width: 100%">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="name" label="名称" width="200" />
        <el-table-column prop="description" label="描述" />
        <el-table-column prop="created_at" label="创建时间" width="200">
          <template #default="scope">
            {{ formatDate(scope.row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200">
          <template #default="scope">
            <el-button type="primary" link @click="editItem(scope.row)">编辑</el-button>
            <el-button type="danger" link @click="deleteItem(scope.row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑物品' : '添加物品'" width="500px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="80px">
        <el-form-item label="名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入物品名称" />
        </el-form-item>
        <el-form-item label="描述" prop="description">
          <el-input
            v-model="form.description"
            type="textarea"
            placeholder="请输入物品描述"
            :rows="3"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" @click="submitForm">确定</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage, type FormInstance, type FormRules } from 'element-plus'
import { itemApi, type Item, type ItemCreate } from '../api'

const items = ref<Item[]>([])
const dialogVisible = ref(false)
const isEdit = ref(false)
const editId = ref<number | null>(null)
const formRef = ref<FormInstance>()

const form = ref<ItemCreate>({
  name: '',
  description: ''
})

const rules: FormRules = {
  name: [{ required: true, message: '请输入物品名称', trigger: 'blur' }]
}

const formatDate = (dateString: string) => {
  const date = new Date(dateString)
  return date.toLocaleString('zh-CN')
}

const fetchItems = async () => {
  try {
    const response = await itemApi.getItems()
    items.value = response.data
  } catch (error) {
    ElMessage.error('获取物品列表失败')
    console.error(error)
  }
}

const showAddDialog = () => {
  isEdit.value = false
  editId.value = null
  form.value = { name: '', description: '' }
  dialogVisible.value = true
}

const editItem = (row: Item) => {
  isEdit.value = true
  editId.value = row.id
  form.value = {
    name: row.name,
    description: row.description || ''
  }
  dialogVisible.value = true
}

const deleteItem = async (row: Item) => {
  try {
    await itemApi.deleteItem(row.id)
    ElMessage.success('删除成功')
    fetchItems()
  } catch (error) {
    ElMessage.error('删除失败')
    console.error(error)
  }
}

const submitForm = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (valid) {
      try {
        if (isEdit.value && editId.value) {
          await itemApi.updateItem(editId.value, form.value)
          ElMessage.success('更新成功')
        } else {
          await itemApi.createItem(form.value)
          ElMessage.success('添加成功')
        }
        dialogVisible.value = false
        fetchItems()
      } catch (error) {
        ElMessage.error(isEdit.value ? '更新失败' : '添加失败')
        console.error(error)
      }
    }
  })
}

onMounted(() => {
  fetchItems()
})
</script>

<style scoped>
.home-container {
  max-width: 1200px;
  margin: 0 auto;
}

.header-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}
</style>