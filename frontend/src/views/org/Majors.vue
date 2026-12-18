<template>
  <div class="page">
    <div class="page-header">
      <div>
        <h1 class="page-title">Majors</h1>
        <p class="page-subtitle">Majors group classes and drive the major-level ranking.</p>
      </div>
      <el-button type="primary" @click="openCreate">
        <el-icon><Plus /></el-icon>
        New major
      </el-button>
    </div>

    <div class="table-card">
      <el-table v-loading="loading" :data="rows" size="default" empty-text="No majors yet">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="name" label="Major name" min-width="220" />
        <el-table-column prop="code" label="Code" width="130" />
        <el-table-column label="Created" width="170">
          <template #default="{ row }">{{ formatDateTime(row.createdAt) }}</template>
        </el-table-column>
        <el-table-column label="Actions" width="150" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" @click="openEdit(row)">Edit</el-button>
            <el-button link type="danger" @click="remove(row)">Delete</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <el-dialog v-model="dialogVisible" :title="editingId ? 'Edit major' : 'New major'" width="460px" destroy-on-close>
      <el-form label-position="top">
        <el-form-item label="Major name" required>
          <el-input v-model="form.name" maxlength="100" placeholder="e.g. Computer Science" />
        </el-form-item>
        <el-form-item label="Code" required>
          <el-input v-model="form.code" maxlength="30" placeholder="e.g. CS" />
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
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { createMajor, deleteMajor, listMajors, updateMajor } from '@/api/org'
import { formatDateTime } from '@/utils/format'

const rows = ref([])
const loading = ref(false)
const saving = ref(false)
const dialogVisible = ref(false)
const editingId = ref(null)
const form = reactive({ name: '', code: '' })

async function load() {
  loading.value = true
  try {
    rows.value = await listMajors()
  } finally {
    loading.value = false
  }
}

function openCreate() {
  editingId.value = null
  form.name = ''
  form.code = ''
  dialogVisible.value = true
}

function openEdit(row) {
  editingId.value = row.id
  form.name = row.name
  form.code = row.code
  dialogVisible.value = true
}

async function submit() {
  if (!form.name.trim() || !form.code.trim()) {
    ElMessage.warning('Major name and code are required')
    return
  }
  saving.value = true
  try {
    if (editingId.value) {
      await updateMajor(editingId.value, { name: form.name.trim(), code: form.code.trim() })
      ElMessage.success('Major updated')
    } else {
      await createMajor({ name: form.name.trim(), code: form.code.trim() })
      ElMessage.success('Major created')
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
    await ElMessageBox.confirm(`Delete major "${row.name}"?`, 'Delete major', {
      type: 'warning',
      confirmButtonText: 'Delete',
      cancelButtonText: 'Cancel'
    })
  } catch (error) {
    return
  }
  try {
    await deleteMajor(row.id)
    ElMessage.success('Major deleted')
    await load()
  } catch (error) {
    // Interceptor displays the server message.
  }
}

onMounted(load)
</script>
