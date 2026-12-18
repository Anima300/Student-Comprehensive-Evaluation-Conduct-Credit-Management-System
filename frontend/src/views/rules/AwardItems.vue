<template>
  <div class="page">
    <div class="page-header">
      <div>
        <h1 class="page-title">Award Items</h1>
        <p class="page-subtitle">
          Bonus and deduction rules. Default points and the reviewer range come from the database, never from frontend constants.
        </p>
      </div>
      <el-button type="primary" @click="openCreate">
        <el-icon><Plus /></el-icon>
        New award item
      </el-button>
    </div>

    <div class="toolbar">
      <el-select v-model="filterCategoryId" placeholder="All categories" clearable style="width: 250px">
        <el-option v-for="category in selectableCategories" :key="category.id" :label="category.name" :value="category.id" />
      </el-select>
      <el-button @click="load">
        <el-icon><Refresh /></el-icon>
        Refresh
      </el-button>
    </div>

    <div class="table-card">
      <el-table v-loading="loading" :data="filteredRows" size="default" empty-text="No award items configured">
        <el-table-column prop="id" label="ID" width="70" />
        <el-table-column label="Category" min-width="190">
          <template #default="{ row }">
            <div>{{ row.categoryName }}</div>
            <el-tag :type="categoryTypeType(row.categoryType)" effect="plain" size="small">
              {{ categoryTypeLabel(row.categoryType) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="name" label="Award item" min-width="220" />
        <el-table-column label="Default points" width="120" align="right">
          <template #default="{ row }">{{ formatPoints(row.points) }}</template>
        </el-table-column>
        <el-table-column label="Reviewer range" width="140" align="center">
          <template #default="{ row }">{{ row.minPoints ?? '0' }}–{{ row.maxPoints ?? '∞' }}</template>
        </el-table-column>
        <el-table-column prop="description" label="Description" min-width="240" show-overflow-tooltip />
        <el-table-column label="Status" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 'ACTIVE' ? 'success' : 'info'" effect="plain" round>
              {{ row.status === 'ACTIVE' ? 'Active' : 'Disabled' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="Actions" width="150" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" @click="openEdit(row)">Edit</el-button>
            <el-button link type="danger" @click="remove(row)">Delete</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <el-dialog v-model="dialogVisible" :title="editingId ? 'Edit award item' : 'New award item'" width="560px" destroy-on-close>
      <el-form label-position="top">
        <el-form-item label="Category" required>
          <el-select v-model="form.categoryId" placeholder="Select a bonus or deduction category" style="width: 100%">
            <el-option v-for="category in selectableCategories" :key="category.id" :label="category.name" :value="category.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="Award item name" required>
          <el-input v-model="form.name" maxlength="150" />
        </el-form-item>
        <el-row :gutter="14">
          <el-col :span="8">
            <el-form-item label="Default points" required>
              <el-input-number v-model="form.points" :min="0" :step="0.5" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="Minimum points">
              <el-input-number v-model="form.minPoints" :min="0" :step="0.5" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="Maximum points">
              <el-input-number v-model="form.maxPoints" :min="0" :step="0.5" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="Description">
          <el-input v-model="form.description" type="textarea" :rows="2" maxlength="500" show-word-limit />
        </el-form-item>
        <el-form-item label="Status">
          <el-select v-model="form.status" style="width: 100%">
            <el-option label="Active" value="ACTIVE" />
            <el-option label="Disabled" value="DISABLED" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">Cancel</el-button>
        <el-button type="primary" :loading="saving" @click="submit">Save</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { listCategories } from '@/api/category'
import { createRule, deleteRule, listRules, updateRule } from '@/api/rule'
import { categoryTypeLabel, categoryTypeType, formatPoints } from '@/utils/format'

const rows = ref([])
const categories = ref([])
const loading = ref(false)
const saving = ref(false)
const dialogVisible = ref(false)
const editingId = ref(null)
const filterCategoryId = ref(null)
const form = reactive({
  categoryId: null,
  name: '',
  points: 0,
  minPoints: null,
  maxPoints: null,
  description: '',
  status: 'ACTIVE'
})

const selectableCategories = computed(() => categories.value.filter((c) => c.type !== 'BASE'))
const filteredRows = computed(() => {
  if (!filterCategoryId.value) return rows.value
  return rows.value.filter((r) => r.categoryId === filterCategoryId.value)
})

async function load() {
  loading.value = true
  try {
    const [categoryList, ruleList] = await Promise.all([listCategories(), listRules()])
    categories.value = categoryList
    rows.value = ruleList
  } finally {
    loading.value = false
  }
}

function openCreate() {
  editingId.value = null
  const preferred =
    selectableCategories.value.find((c) => c.id === filterCategoryId.value) || selectableCategories.value[0]
  form.categoryId = preferred?.id ?? null
  form.name = ''
  form.points = 0
  form.minPoints = null
  form.maxPoints = null
  form.description = ''
  form.status = 'ACTIVE'
  dialogVisible.value = true
}

function openEdit(row) {
  editingId.value = row.id
  form.categoryId = row.categoryId
  form.name = row.name
  form.points = Number(row.points)
  form.minPoints = row.minPoints === null || row.minPoints === undefined ? null : Number(row.minPoints)
  form.maxPoints = row.maxPoints === null || row.maxPoints === undefined ? null : Number(row.maxPoints)
  form.description = row.description || ''
  form.status = row.status
  dialogVisible.value = true
}

async function submit() {
  if (!form.categoryId || !form.name.trim()) {
    ElMessage.warning('Category and name are required')
    return
  }
  if (form.points === null || form.points === undefined) {
    ElMessage.warning('Default points are required')
    return
  }
  saving.value = true
  try {
    const payload = {
      categoryId: form.categoryId,
      name: form.name.trim(),
      points: form.points,
      minPoints: form.minPoints,
      maxPoints: form.maxPoints,
      description: form.description,
      status: form.status
    }
    if (editingId.value) {
      await updateRule(editingId.value, payload)
      ElMessage.success('Award item updated')
    } else {
      await createRule(payload)
      ElMessage.success('Award item created')
    }
    dialogVisible.value = false
    await load()
  } catch (error) {
    // Interceptor displays the server message.
  } finally {
    saving.value = false
  }
}

async function remove(row) {
  try {
    await ElMessageBox.confirm(`Delete award item "${row.name}"? This fails if applications or deductions use it.`, 'Delete award item', {
      type: 'warning',
      confirmButtonText: 'Delete',
      cancelButtonText: 'Cancel'
    })
  } catch (error) {
    return
  }
  try {
    await deleteRule(row.id)
    ElMessage.success('Award item deleted')
    await load()
  } catch (error) {
    // Interceptor displays the server message.
  }
}

onMounted(load)
</script>
