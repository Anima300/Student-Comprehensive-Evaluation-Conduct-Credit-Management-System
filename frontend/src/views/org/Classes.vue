<template>
  <div class="page">
    <div class="page-header">
      <div>
        <h1 class="page-title">Classes</h1>
        <p class="page-subtitle">Each class belongs to a major and can have exactly one class representative.</p>
      </div>
      <el-button type="primary" @click="openCreate">
        <el-icon><Plus /></el-icon>
        New class
      </el-button>
    </div>

    <div class="table-card">
      <el-table v-loading="loading" :data="rows" size="default" empty-text="No classes yet">
        <el-table-column prop="id" label="ID" width="75" />
        <el-table-column prop="name" label="Class" min-width="200" />
        <el-table-column prop="majorName" label="Major" min-width="170" />
        <el-table-column prop="grade" label="Grade" width="90" />
        <el-table-column label="Representative" min-width="160">
          <template #default="{ row }">
            <span v-if="row.repName">{{ row.repName }}</span>
            <span v-else class="muted">Not assigned</span>
          </template>
        </el-table-column>
        <el-table-column prop="studentCount" label="Students" width="100" align="center" />
        <el-table-column label="Actions" width="150" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" @click="openEdit(row)">Edit</el-button>
            <el-button link type="danger" @click="remove(row)">Delete</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <el-dialog v-model="dialogVisible" :title="editingId ? 'Edit class' : 'New class'" width="520px" destroy-on-close>
      <el-form label-position="top">
        <el-form-item label="Class name" required>
          <el-input v-model="form.name" maxlength="100" placeholder="e.g. Computer Science 2401" />
        </el-form-item>
        <el-form-item label="Major" required>
          <el-select v-model="form.majorId" placeholder="Select a major" style="width: 100%">
            <el-option v-for="major in majors" :key="major.id" :label="major.name" :value="major.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="Grade / enrollment year">
          <el-input-number v-model="form.grade" :min="2000" :max="2100" :step="1" style="width: 100%" />
        </el-form-item>
        <el-form-item label="Class representative (optional)">
          <el-select v-model="form.repUserId" placeholder="Not assigned" clearable style="width: 100%">
            <el-option
              v-for="rep in reps"
              :key="rep.id"
              :label="`${rep.realName} · ${rep.className || 'no class'}`"
              :value="rep.id"
            />
          </el-select>
          <div class="muted" style="font-size: 12px; margin-top: 6px">
            Assigning a representative here also removes that representative from any previous class.
          </div>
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
import { createClass, deleteClass, listClasses, listMajors, listUsers, updateClass } from '@/api/org'

const rows = ref([])
const majors = ref([])
const reps = ref([])
const loading = ref(false)
const saving = ref(false)
const dialogVisible = ref(false)
const editingId = ref(null)
const form = reactive({ name: '', majorId: null, grade: null, repUserId: null })

async function load() {
  loading.value = true
  try {
    rows.value = await listClasses()
  } finally {
    loading.value = false
  }
}

async function loadOptions() {
  const [majorList, repPage] = await Promise.all([
    listMajors(),
    listUsers({ role: 'REP', page: 1, size: 200 })
  ])
  majors.value = majorList
  reps.value = repPage.records || []
}

function openCreate() {
  editingId.value = null
  form.name = ''
  form.majorId = null
  form.grade = null
  form.repUserId = null
  dialogVisible.value = true
}

function openEdit(row) {
  editingId.value = row.id
  form.name = row.name
  form.majorId = row.majorId
  form.grade = row.grade
  form.repUserId = row.repUserId
  dialogVisible.value = true
}

async function submit() {
  if (!form.name.trim() || !form.majorId) {
    ElMessage.warning('Class name and major are required')
    return
  }
  saving.value = true
  try {
    const payload = {
      name: form.name.trim(),
      majorId: form.majorId,
      grade: form.grade,
      repUserId: form.repUserId || null
    }
    if (editingId.value) {
      await updateClass(editingId.value, payload)
      ElMessage.success('Class updated')
    } else {
      await createClass(payload)
      ElMessage.success('Class created')
    }
    dialogVisible.value = false
    await Promise.all([load(), loadOptions()])
  } catch (error) {
    // Interceptor displays the server message.
  } finally {
    saving.value = false
  }
}

async function remove(row) {
  try {
    await ElMessageBox.confirm(`Delete class "${row.name}"?`, 'Delete class', {
      type: 'warning',
      confirmButtonText: 'Delete',
      cancelButtonText: 'Cancel'
    })
  } catch (error) {
    return
  }
  try {
    await deleteClass(row.id)
    ElMessage.success('Class deleted')
    await load()
  } catch (error) {
    // Interceptor displays the server message.
  }
}

onMounted(async () => {
  await Promise.all([load(), loadOptions()])
})
</script>
