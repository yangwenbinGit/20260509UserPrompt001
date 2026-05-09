<template>
  <div>
    <div class="page-card" style="margin-bottom: 20px;">
      <h2 class="page-title">月度统计</h2>
      <el-table :data="monthlyStats" style="width: 100%;">
        <el-table-column prop="month" label="月份" width="120" />
        <el-table-column label="收入">
          <template #default="{ row }">
            <span style="color: #67c23a;">¥{{ row.income.toFixed(2) }}</span>
          </template>
        </el-table-column>
        <el-table-column label="支出">
          <template #default="{ row }">
            <span style="color: #f56c6c;">¥{{ row.expense.toFixed(2) }}</span>
          </template>
        </el-table-column>
        <el-table-column label="结余">
          <template #default="{ row }">
            <span :style="{ color: (row.income - row.expense) >= 0 ? '#67c23a' : '#f56c6c' }">
              ¥{{ (row.income - row.expense).toFixed(2) }}
            </span>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <div class="page-card">
      <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px;">
        <h2 class="page-title" style="margin: 0;">支出分类占比</h2>
        <div>
          <el-date-picker
            v-model="dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            value-format="YYYY-MM-DD"
            @change="onDateRangeChange"
          />
        </div>
      </div>
      <div style="display: flex;">
        <div ref="pieChartRef" style="width: 50%; height: 400px;"></div>
        <div style="width: 50%; padding-left: 20px;">
          <el-table :data="categoryStats" style="width: 100%;">
            <el-table-column prop="category_name" label="分类" />
            <el-table-column prop="total" label="金额">
              <template #default="{ row }">
                ¥{{ row.total.toFixed(2) }}
              </template>
            </el-table-column>
            <el-table-column prop="percentage" label="占比">
              <template #default="{ row }">
                {{ row.percentage }}%
              </template>
            </el-table-column>
          </el-table>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, nextTick } from 'vue'
import * as echarts from 'echarts'
import { ElMessage } from 'element-plus'
import api from '../api'

const pieChartRef = ref(null)
let pieChart = null
const monthlyStats = ref([])
const categoryStats = ref([])
const dateRange = ref([])

const COLORS = [
  '#667eea', '#764ba2', '#f093fb', '#f5576c',
  '#4facfe', '#00f2fe', '#43e97b', '#38f9d7',
  '#fa709a', '#fee140', '#30cfd0', '#330867'
]

async function loadMonthlyStats() {
  try {
    const res = await api.getMonthlyStats()
    monthlyStats.value = res.data
  } catch (e) {
    ElMessage.error('加载月度统计失败')
  }
}

async function loadCategoryStats() {
  const params = {}
  if (dateRange.value && dateRange.value.length === 2) {
    params.start_date = dateRange.value[0]
    params.end_date = dateRange.value[1]
  }
  try {
    const res = await api.getCategoryStats(params)
    categoryStats.value = res.data
    renderPieChart()
  } catch (e) {
    ElMessage.error('加载分类统计失败')
  }
}

function renderPieChart() {
  if (!pieChartRef.value) return
  
  if (!pieChart) {
    pieChart = echarts.init(pieChartRef.value)
  }

  if (categoryStats.value.length === 0) {
    pieChart.setOption({
      title: {
        text: '暂无支出数据',
        left: 'center',
        top: 'center'
      }
    })
    return
  }

  pieChart.setOption({
    tooltip: {
      trigger: 'item',
      formatter: '{b}: ¥{c} ({d}%)'
    },
    legend: {
      orient: 'vertical',
      left: 'left',
      top: 'center'
    },
    series: [
      {
        type: 'pie',
        radius: ['40%', '70%'],
        avoidLabelOverlap: false,
        itemStyle: {
          borderRadius: 10,
          borderColor: '#fff',
          borderWidth: 2
        },
        label: {
          show: false,
          position: 'center'
        },
        emphasis: {
          label: {
            show: true,
            fontSize: 20,
            fontWeight: 'bold',
            formatter: '{b}\n{d}%'
          }
        },
        labelLine: {
          show: false
        },
        data: categoryStats.value.map((item, index) => ({
          value: item.total,
          name: item.category_name,
          itemStyle: { color: COLORS[index % COLORS.length] }
        }))
      }
    ]
  })
}

function onDateRangeChange() {
  loadCategoryStats()
}

onMounted(() => {
  loadMonthlyStats()
  nextTick(() => {
    loadCategoryStats()
  })
  window.addEventListener('resize', () => {
    pieChart?.resize()
  })
})

onUnmounted(() => {
  pieChart?.dispose()
})
</script>
