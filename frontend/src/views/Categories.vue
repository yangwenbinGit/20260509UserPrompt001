<template>
  <div class="page-card">
    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px;">
      <h2 class="page-title" style="margin: 0;">分类管理</h2>
      <el-button type="primary" @click="openDialog">
        <el-icon><Plus /></el-icon>
        添加分类
      </el-button>
    </div>
    <el-tabs v-model="activeTab">
      <el-tab-pane label="支出分类" name="expense">
        <el-table :data="expenseCategories" style="width: 100%;">
          <el-table-column prop="id" label="ID" width="80" />
          <el-table-column prop="name" label="分类名称" />
          <el-table-column prop="created_at" label="创建时间" width="200">
            <template #default="{ row }">
              {{ formatDate(row.created_at) }}
            </template>
          </el-table-column>
          <el-table-column label="操作" width="120">
            <template #default="{ row }">
              <el-button type="danger" size="small" @click="handleDelete(row)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-tab-pane>
      <el-tab-pane label="收入分类" name="income">
        <el-table :data="incomeCategories" style="width: 100%;">
          <el-table-column prop="id" label="ID" width="80" />
          <el-table-column prop="name" label="分类名称" />
          <el-table-column prop="created_at" label="创建时间" width="200">
            <template #default="{ row }">
              {{ formatDate(row.created_at) }}
            </template>
          </el-table-column>
          <el-table-column label="操作" width="120">
            <template #default="{ row }">
              <el-button type="danger" size="small" @click="handleDelete(row)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-tab-pane>
    </el-tabs>
  </div>

  <el-dialog v-model="dialogVisible" title="添加分类" width="400px">
    <el-form :model="categoryForm" label-width="80px">
      <el-form-item label="类型">
        <el-radio-group v-model="categoryForm.type">
          <el-radio-button value="expense">支出</el-radio-button>
          <el-radio-button value="income">收入</el-radio-button>
        </el-radio-group>
      </el-form-item>
      <el-form-item label="名称">
        <el-input v-model="categoryForm.name" placeholder="请输入分类名称" />
      </el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="dialogVisible = false">取消</el-button>
      <el-button type="primary" @click="handleAdd" :loading="adding">确定</el-button>
    </template>
  </el-dialog>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import api from '../api'

const activeTab = ref('expense')
const categories = ref([])
const dialogVisible = ref(false)
const adding = ref(false)
const categoryForm = ref({
  type: 'expense',
  name: ''
})

const expenseCategories = computed(() => categories.value.filter(c => c.type === 'expense'))
const incomeCategories = computed(() => categories.value.filter(c => c.type === 'income'))

function formatDate(dateStr) {
  return new Date(dateStr).toLocaleString('zh-CN')
}

async function loadCategories() {
  try {
    const res = await api.getCategories()
    categories.value = res.data
  } catch (e) {
    ElMessage.error('加载分类失败')
  }
}

function openDialog() {
  categoryForm.value = { type: activeTab.value, name: '' }
  dialogVisible.value = true
}

async function handleAdd() {
  if (!categoryForm.value.name.trim()) {
    ElMessage.warning('请输入分类名称')
    return
  }
  adding.value = true
  try {
    await api.createCategory(categoryForm.value)
    ElMessage.success('添加成功')
    dialogVisible.value = false
    await loadCategories()
  } catch (e) {
    ElMessage.error(e.response?.data?.detail || '添加失败')
  } finally {
    adding.value = false
  }
}

async function handleDelete(row) {
  try {
    await ElMessageBox.confirm(
      `确定要删除分类"${row.name}"吗？\n\n注意：该分类下的历史记录不会被删除，仍可在历史记录中查看。`,
      '提示',
      {
        confirmButtonText: '确定删除',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    await api.deleteCategory(row.id)
    ElMessage.success('删除成功，历史记录已保留')
    await loadCategories()
  } catch (e) {
    if (e !== 'cancel') {
      ElMessage.error(e.response?.data?.detail || '删除失败')
    }
  }
}

onMounted(() => {
  loadCategories()
})
</script>
