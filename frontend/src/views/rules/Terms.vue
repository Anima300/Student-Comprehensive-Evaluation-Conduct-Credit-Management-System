<template>
  <div class="page">
    <div class="page-header">
      <div>
        <h1 class="page-title">Evaluation Terms</h1>
        <p class="page-subtitle">
          A term moves through OPEN → REVIEW_L1 → REVIEW_L2 → CALCULATED → PUBLISHED. Every transition is checked against the database transition matrix and audited.
        </p>
      </div>
      <el-button type="primary" @click="openCreate">
        <el-icon><Plus /></el-icon>
        New term
      </el-button>
    </div>

    <div class="table-card">
      <el-table v-loading="loading" :data="rows" size="default" empty-text="No terms yet">
        <el-table-column prop="id" label="ID" width="70" />
        <el-table-column prop="name" label="Term" min-width="170" />
        <el-table-column label="Start" width="120">
          <template #default="{ row }">{{ formatDate(row.startDate) }}</template>
        </el-table-column>
        <el-table-column label="End" width="120">
          <template #default="{ row }">{{ formatDate(row.endDate) }}</template>
        </el-table-column>
        <el-table-column label="Status" width="130">
          <template #default="{ row }">
            <el-tag :type="termStatusType(row.status)" effect="light" round>{{ termStatusLabel(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="Results" width="90" align="center">
          <template #default="{ row }">{{ row.resultCount ?? 0 }}</template>
        </el-table-column>
        <el-table-column label="Status actions" min-width="360">
          <template #default="{ row }">
            <div class="action-wrap">
              <el-button
                v-if="row.status === 'REVIEW_L2'"
                size="small"
                type="primary"
                :loading="calculatingId === row.id"
                @click="calculate(row)"
              >
                <el-icon><Refresh /></el-icon>
                Calculate results
              </el-button>
              <el-button
                v-for="target in row.allowedNextStatuses"
                :key="target"
                size="small"
                plain
                @click="transition(row, target)"
              >
                {{ statusActionLabel(target) }}
              </el-button>
              <span v-if="row.status === 'ARCHIVED'" class="muted">Archived terms are terminal</span>
              <span v-if="row.status === 'CALCULATED'" class="muted">Use Ranking to inspect results, or publish here.</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="Actions" width="130" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" @click="openEdit(row)">Edit</el-button>
            <el-button link type="danger" @click="remove(row)">Delete</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <el-dialog v-model="dialogVisible" :title="editingId ? 'Edit term' : 'New term'" width="500px" destroy-on-close>
      <el-form label-position="top">
        <el-form-item label="Term name" required>
          <el-input v-model="form.name" maxlength="100" placeholder="e.g. 2026-2027-1" />
        </el-form-item>
        <el-form-item label="Start date">
          <el-date-picker v-model="form.startDate" type="date" value-format="YYYY-MM-DD" style="width: 100%" />
        </el-form-item>
        <el-form-item label="End date">
          <el-date-picker v-model="form.endDate" type="date" value-format="YYYY-MM-DD" style="width: 100%" />
        </el-form-item>
        <div v-if="!editingId" class="muted" style="font-size: 12px">
          New terms start in OPEN so students can submit applications.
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
import { changeTermStatus, createTerm, deleteTerm, listTerms, updateTerm } from '@/api/term'
import { calculateResults } from '@/api/result'
import { formatDate, termStatusLabel, termStatusType } from '@/utils/format'

const rows = ref([])
const loading = ref(false)
const saving = ref(false)
const calculatingId = ref(null)
const dialogVisible = ref(false)
const editingId = ref(null)
const form = reactive({ name: '', startDate: null, endDate: null })

function statusActionLabel(status) {
  const labels = {
    OPEN: 'Reopen submissions',
    REVIEW_L1: 'Open Tier-1 review',
    REVIEW_L2: 'Open Tier-2 review',
    PUBLISHED: 'Publish',
    ARCHIVED: 'Archive',
    CALCULATED: 'Calculate results'
  }
  return labels[status] || status
}

async function load() {
  loading.value = true
  try {
    rows.value = await listTerms()
  } finally {
    loading.value = false
  }
}

function openCreate() {
  editingId.value = null
  form.name = ''
  form.startDate = null
  form.endDate = null
  dialogVisible.value = true
}

function openEdit(row) {
  editingId.value = row.id
  form.name = row.name
  form.startDate = row.startDate
  form.endDate = row.endDate
  dialogVisible.value = true
}

async function submit() {
  if (!form.name.trim()) {
    ElMessage.warning('Term name is required')
    return
  }
  saving.value = true
  try {
    const payload = {
      name: form.name.trim(),
      startDate: form.startDate || null,
      endDate: form.endDate || null
    }
    if (editingId.value) {
      await updateTerm(editingId.value, payload)
      ElMessage.success('Term updated')
    } else {
      await createTerm(payload)
      ElMessage.success('Term created in OPEN status')
    }
    dialogVisible.value = false
    await load()
  } catch (error) {
    // Interceptor displays the server message.
  } finally {
    saving.value = false
  }
}

async function transition(row, target) {
  const risky =
    target === 'PUBLISHED' ||
    target === 'ARCHIVED' ||
    ['PUBLISHED', 'CALCULATED'].includes(row.status)
  if (risky) {
    try {
      await ElMessageBox.confirm(
        `Move "${row.name}" from ${termStatusLabel(row.status)} to ${termStatusLabel(target)}?`,
        'Change term status',
        { type: 'warning', confirmButtonText: 'Continue', cancelButtonText: 'Cancel' }
      )
    } catch (error) {
      return
    }
  }
  try {
    await changeTermStatus(row.id, target)
    ElMessage.success(`Term moved to ${termStatusLabel(target)}`)
    await load()
  } catch (error) {
    // Interceptor displays the server message.
  }
}

async function calculate(row) {
  calculatingId.value = row.id
  try {
    await calculateResults(row.id)
    ElMessage.success('Results calculated and ranked')
    await load()
  } catch (error) {
    // Interceptor displays the server message.
  } finally {
    calculatingId.value = null
  }
}

async function remove(row) {
  try {
    await ElMessageBox.confirm(`Delete term "${row.name}"? This fails if evaluation data exists.`, 'Delete term', {
      type: 'warning',
      confirmButtonText: 'Delete',
      cancelButtonText: 'Cancel'
    })
  } catch (error) {
    return
  }
  try {
    await deleteTerm(row.id)
    ElMessage.success('Term deleted')
    await load()
  } catch (error) {
    // Interceptor displays the server message.
  }
}

onMounted(load)
</script>

<style scoped>
.action-wrap {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
}
</style>
