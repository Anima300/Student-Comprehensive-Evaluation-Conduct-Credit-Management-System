<template>
  <div class="page">
    <div class="page-header">
      <div>
        <h1 class="page-title">Evaluation Categories</h1>
        <p class="page-subtitle">
          Category weights and caps drive the scoring formula. BASE and BONUS categories use weight × capped points; DEDUCTION categories are summed directly.
        </p>
      </div>
      <el-button type="primary" @click="openCreate">
        <el-icon><Plus /></el-icon>
        New category
      </el-button>
    </div>

    <div class="table-card">
      <el-table v-loading="loading" :data="rows" size="default" empty-text="No categories configured">
        <el-table-column prop="id" label="ID" width="70" />
        <el-table-column prop="name" label="Category" min-width="190" />
        <el-table-column prop="code" label="Code" width="150" />
        <el-table-column label="Type" width="110">
          <template #default="{ row }">
            <el-tag :type="categoryTypeType(row.type)" effect="light" round>{{ categoryTypeLabel(row.type) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="Weight" width="100" align="right">
          <template #default="{ row }">{{ Number(row.weight).toFixed(4) }}</template>
        </el-table-column>
        <el-table-column label="Max score" width="110" align="right">
          <template #default="{ row }">{{ formatScore(row.maxScore) }}</template>
        </el-table-column>
        <el-table-column prop="sortOrder" label="Order" width="80" align="center" />
        <el-table-column label="Status" width="110">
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

    <el-dialog v-model="dialogVisible" :title="editingId ? 'Edit category' : 'New category'" width="560px" destroy-on-close>
      <el-form label-position="top">
        <el-row :gutter="14">
          <el-col :span="12">
            <el-form-item label="Name" required>
              <el-input v-model="form.name" maxlength="100" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="Code" required>
              <el-input v-model="form.code" maxlength="50" placeholder="e.g. VOLUNTEER" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="14">
          <el-col :span="12">
            <el-form-item label="Type" required>
              <el-select v-model="form.type" style="width: 100%">
                <el-option label="Base" value="BASE" />
                <el-option label="Bonus" value="BONUS" />
                <el-option label="Deduction" value="DEDUCTION" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="Status">
              <el-select v-model="form.status" style="width: 100%">
                <el-option label="Active" value="ACTIVE" />
                <el-option label="Disabled" value="DISABLED" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="14">
          <el-col :span="12">
            <el-form-item label="Weight" required>
              <el-input-number v-model="form.weight" :min="0" :step="0.05" :precision="4" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="Maximum score (cap)" required>
              <el-input-number v-model="form.maxScore" :min="0" :step="1" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="Sort order">
          <el-input-number v-model="form.sortOrder" :min="0" :step="1" style="width: 100%" />
        </el-form-item>
        <div class="muted" style="font-size: 12px">
          Changing the type is blocked once the category has scoring data. Prefer disabling a category over deleting it after results exist.
        </div>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">Cancel</el-button>
        <el-button type="primary" :loading="saving" @click="submit">Save</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { createCategory, deleteCategory, listCategories, updateCategory } from '@/api/category'
import { categoryTypeLabel, categoryTypeType, formatScore } from '@/utils/format'

const rows = ref([])
const loading = ref(false)
const saving = ref(false)
const dialogVisible = ref(false)
const editingId = ref(null)
const form = reactive({
  name: '',
  code: '',
  type: 'BASE',
  weight: 1,
  maxScore: 100,
  sortOrder: 0,
  status: 'ACTIVE'
})

async function load() {
  loading.value = true
  try {
    rows.value = await listCategories()
  } finally {
    loading.value = false
  }
}

function openCreate() {
  editingId.value = null
  form.name = ''
  form.code = ''
  form.type = 'BASE'
  form.weight = 1
  form.maxScore = 100
  form.sortOrder = 0
  form.status = 'ACTIVE'
  dialogVisible.value = true
}

function openEdit(row) {
  editingId.value = row.id
  form.name = row.name
  form.code = row.code
  form.type = row.type
  form.weight = Number(row.weight)
  form.maxScore = Number(row.maxScore)
  form.sortOrder = row.sortOrder
  form.status = row.status
  dialogVisible.value = true
}

async function submit() {
  if (!form.name.trim() || !form.code.trim()) {
    ElMessage.warning('Name and code are required')
    return
  }
  saving.value = true
  try {
    const payload = {
      name: form.name.trim(),
      code: form.code.trim(),
      type: form.type,
      weight: form.weight,
      maxScore: form.maxScore,
      sortOrder: form.sortOrder,
      status: form.status
    }
    if (editingId.value) {
      await updateCategory(editingId.value, payload)
      ElMessage.success('Category updated')
    } else {
      await createCategory(payload)
      ElMessage.success('Category created')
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
    await ElMessageBox.confirm(`Delete category "${row.name}"? This fails if rules or scoring data exist.`, 'Delete category', {
      type: 'warning',
      confirmButtonText: 'Delete',
      cancelButtonText: 'Cancel'
    })
  } catch (error) {
    return
  }
  try {
    await deleteCategory(row.id)
    ElMessage.success('Category deleted')
    await load()
  } catch (error) {
    // Interceptor displays the server message.
  }
}

onMounted(load)
</script>
