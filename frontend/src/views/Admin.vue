<template>
  <div>
    <div class="page-card" style="margin-bottom: 20px;">
      <h2 class="page-title">用户统计</h2>
      <div style="margin-bottom: 15px;">
        <el-input
          v-model="searchUser"
          placeholder="搜索用户名或邮箱"
          style="width: 300px; margin-right: 10px;"
          clearable
          @keyup.enter="loadUsers"
        >
          <template #prefix><el-icon><Search /></el-icon></template>
        </el-input>
        <el-button type="primary" @click="loadUsers">搜索</el-button>
      </div>
      <el-table :data="users" style="width: 100%;">
        <el-table-column prop="user_id" label="ID" width="80" />
        <el-table-column prop="username" label="用户名" />
        <el-table-column prop="email" label="邮箱" />
        <el-table-column label="总收入" width="120">
          <template #default="{ row }">
            <span style="color: #67c23a;">¥{{ row.total_income.toFixed(2) }}</span>
          </template>
        </el-table-column>
        <el-table-column label="总支出" width="120">
          <template #default="{ row }">
            <span style="color: #f56c6c;">¥{{ row.total_expense.toFixed(2) }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="transaction_count" label="记账笔数" width="100" />
        <el-table-column label="操作" width="100">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="viewUserTransactions(row)">查看记录</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <div class="page-card">
      <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px;">
        <h2 class="page-title" style="margin: 0;">
          {{ selectedUser ? `用户"${selectedUser.username}"的记账记录` : '全部记账记录' }}
        </h2>
        <div>
          <el-date-picker
            v-model="dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            value-format="YYYY-MM-DD"
            style="margin-right: 10px;"
          />
          <el-button type="primary" @click="loadTransactions">查询</el-button>
          <el-button @click="clearFilter" v-if="selectedUser">清除筛选</el-button>
        </div>
      </div>
      <el-table :data="transactions" style="width: 100%;">
        <el-table-column prop="date" label="日期" width="120" />
        <el-table-column prop="username" label="用户" width="120" />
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
      </el-table>
      <div v-if="transactions.length === 0" style="text-align: center; padding: 40px; color: #909399;">
        暂无记录
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import api from '../api'

const searchUser = ref('')
const users = ref([])
const transactions = ref([])
const dateRange = ref([])
const selectedUser = ref(null)

async function loadUsers() {
  try {
    const params = searchUser.value ? { search: searchUser.value } : {}
    const res = await api.adminGetUsers(params)
    users.value = res.data
  } catch (e) {
    ElMessage.error('加载用户列表失败')
  }
}

async function loadTransactions() {
  const params = {}
  if (selectedUser.value) {
    params.user_id = selectedUser.value.user_id
  }
  if (dateRange.value && dateRange.value.length === 2) {
    params.start_date = dateRange.value[0]
    params.end_date = dateRange.value[1]
  }
  try {
    const res = await api.adminGetTransactions(params)
    transactions.value = res.data
  } catch (e) {
    ElMessage.error('加载记录失败')
  }
}

function viewUserTransactions(user) {
  selectedUser.value = user
  loadTransactions()
}

function clearFilter() {
  selectedUser.value = null
  dateRange.value = []
  loadTransactions()
}

onMounted(() => {
  loadUsers()
  loadTransactions()
})
</script>
