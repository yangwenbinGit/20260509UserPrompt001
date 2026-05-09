<template>
  <div class="page-card">
    <h2 class="page-title">记一笔</h2>
    <el-form :model="form" :rules="rules" ref="formRef" label-width="80px" style="max-width: 500px;">
      <el-form-item label="类型">
        <el-radio-group v-model="form.type" @change="onTypeChange">
          <el-radio-button value="expense">支出</el-radio-button>
          <el-radio-button value="income">收入</el-radio-button>
        </el-radio-group>
      </el-form-item>
      <el-form-item label="金额" prop="amount">
        <el-input-number v-model="form.amount" :min="0.01" :precision="2" step="0.01" placeholder="请输入金额" style="width: 100%;" />
      </el-form-item>
      <el-form-item label="分类" prop="category_id">
        <el-select v-model="form.category_id" placeholder="请选择分类" style="width: 100%;" @change="onCategoryChange">
          <el-option
            v-for="cat in currentCategories"
            :key="cat.id"
            :label="cat.name"
            :value="cat.id"
          />
        </el-select>
      </el-form-item>
      <el-form-item label="日期" prop="date">
        <el-date-picker
          v-model="form.date"
          type="date"
          placeholder="选择日期"
          style="width: 100%;"
          value-format="YYYY-MM-DD"
        />
      </el-form-item>
      <el-form-item label="备注">
        <el-input v-model="form.note" type="textarea" :rows="3" placeholder="可选，填写备注信息" />
      </el-form-item>
      <el-form-item>
        <el-button type="primary" @click="submitForm" :loading="loading">保存</el-button>
        <el-button @click="resetForm">重置</el-button>
      </el-form-item>
    </el-form>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import api from '../api'

const router = useRouter()
const formRef = ref(null)
const loading = ref(false)
const categories = ref([])

const form = reactive({
  type: 'expense',
  amount: null,
  category_id: null,
  category_name: '',
  date: new Date().toISOString().split('T')[0],
  note: ''
})

const rules = {
  amount: [{ required: true, message: '请输入金额', trigger: 'blur' }],
  category_id: [{ required: true, message: '请选择分类', trigger: 'change' }],
  date: [{ required: true, message: '请选择日期', trigger: 'change' }]
}

const currentCategories = computed(() => {
  return categories.value.filter(c => c.type === form.type)
})

async function loadCategories() {
  try {
    const res = await api.getCategories()
    categories.value = res.data
  } catch (e) {
    ElMessage.error('加载分类失败')
  }
}

function onTypeChange() {
  form.category_id = null
  form.category_name = ''
}

function onCategoryChange(val) {
  const cat = categories.value.find(c => c.id === val)
  if (cat) {
    form.category_name = cat.name
  }
}

async function submitForm() {
  if (!formRef.value) return
  await formRef.value.validate(async (valid) => {
    if (valid) {
      loading.value = true
      try {
        await api.createTransaction({ ...form, amount: Number(form.amount) })
        ElMessage.success('保存成功')
        resetForm()
      } catch (e) {
        ElMessage.error(e.response?.data?.detail || '保存失败')
      } finally {
        loading.value = false
      }
    }
  })
}

function resetForm() {
  if (formRef.value) formRef.value.resetFields()
  form.type = 'expense'
  form.amount = null
  form.category_id = null
  form.category_name = ''
  form.date = new Date().toISOString().split('T')[0]
  form.note = ''
}

onMounted(() => {
  loadCategories()
})
</script>
