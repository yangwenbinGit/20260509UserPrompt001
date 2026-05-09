<template>
  <div class="page-card">
    <h2 class="page-title">历史记录</h2>
    
    <el-form :inline="true" :model="filterForm" class="filter-form">
      <el-form-item label="类型">
        <el-select v-model="filterForm.type" placeholder="全部" clearable style="width: 120px;">
          <el-option label="收入" value="income" />
          <el-option label="支出" value="expense" />
        </el-select>
      </el-form-item>
      <el-form-item label="分类">
        <el-select v-model="filterForm.category_id" placeholder="全部" clearable style="width: 150px;">
          <el-option
            v-for="cat in categories"
            :key="cat.id"
            :label="cat.name"
            :value="cat.id"
          />
        </el-select>
      </el-form-item>
      <el-form-item label="时间范围">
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
        <el-button type="primary" @click="handleSearch">查询</el-button>
        <el-button @click="resetFilter">重置</el-button>
      </el-form-item>
    </el-form>

    <el-table :data="records" style="width: 100%;">
      <el-table-column prop="date" label="日期" width="120" />
      <el-table-column prop="type" label="类型" width="80">
        <template #default="{ row }">
          <el-tag :type="row.type === 'income' ? 'success' : 'danger'" size="small">
            {{ row.type === 'income' ? '收入' : '支出' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="category_name" label="分类" width="120" />
      <el-table-column prop="amount" label="金额" width="120">
        <template #default="{ row }">
          <span :style="{ color: row.type === 'income' ? '#67c23a' : '#f56c6c' }">
            {{ row.type === 'income' ? '+' : '-' }}¥{{ row.amount.toFixed(2) }}
          </span>
        </template>
      </el-table-column>
      <el-table-column prop="note" label="备注" />
      <el-table-column label="操作" width="80">
        <template #default="{ row }">
          <el-button type="text" danger @click="handleDelete(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <div v-if="records.length === 0" style="text-align: center; padding: 40px; color: #909399;">
      暂无记录
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import api from '../api'

const categories = ref([])
const records = ref([])
const dateRange = ref([])
const filterForm = reactive({
  type: '',
  category_id: null
})

async function loadCategories() {
  try {
    const res = await api.getCategories()
    categories.value = res.data
  } catch (e) {
    ElMessage.error('加载分类失败')
  }
}

async function loadRecords() {
  const params = {}
  if (filterForm.type) params.type = filterForm.type
  if (filterForm.category_id) params.category_id = filterForm.category_id
  if (dateRange.value && dateRange.value.length === 2) {
    params.start_date = dateRange.value[0]
    params.end_date = dateRange.value[1]
  }
  try {
    const res = await api.getTransactions(params)
    records.value = res.data
  } catch (e) {
    ElMessage.error('加载记录失败')
  }
}

function handleSearch() {
  loadRecords()
}

function resetFilter() {
  filterForm.type = ''
  filterForm.category_id = null
  dateRange.value = []
  loadRecords()
}

async function handleDelete(row) {
  try {
    await ElMessageBox.confirm('确定要删除这条记录吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await api.deleteTransaction(row.id)
    ElMessage.success('删除成功')
    await loadRecords()
  } catch (e) {
    if (e !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

onMounted(() => {
  loadCategories()
  loadRecords()
})
</script>

<style scoped>
.filter-form {
  margin-bottom: 20px;
}
</style>
