<template>
  <div class="page">
    <div class="page-header">
      <div>
        <h1 class="page-title">Deductions</h1>
        <p class="page-subtitle">Record disciplinary or conduct deductions with a rule, reason and optional evidence.</p>
      </div>
      <el-tooltip
        :disabled="!addDisabled"
        :content="addDisabledReason"
        placement="bottom"
      >
        <span>
          <el-button type="primary" :disabled="addDisabled" @click="openCreate">
            <el-icon><Plus /></el-icon>
            Add deduction
          </el-button>
        </span>
      </el-tooltip>
    </div>

    <div class="toolbar">
      <el-select v-model="filters.termId" placeholder="Term" style="width: 230px" @change="loadDeductions">
        <el-option
          v-for="term in terms"
          :key="term.id"
          :label="`${term.name} · ${termStatusLabel(term.status)}`"
          :value="term.id"
        />
      </el-select>
      <el-select v-model="filters.classId" placeholder="Class" style="width: 260px" @change="handleClassChange">
        <el-option v-for="item in classes" :key="item.id" :label="item.name" :value="item.id" />
      </el-select>
      <el-button @click="refresh">
        <el-icon><Refresh /></el-icon>
        Refresh
      </el-button>
      <div class="toolbar-spacer"></div>
      <el-tag type="danger" effect="light" round>Total deduction: {{ formatPoints(totalPoints) }} pts</el-tag>
    </div>

    <el-alert
      v-if="frozen"
      type="warning"
      show-icon
      :closable="false"
      title="This term is PUBLISHED or ARCHIVED. Deductions are read-only until the term is reopened."
      style="margin-bottom: 14px"
    />

    <div class="table-card">
      <el-table v-loading="loading" :data="rows" size="default" empty-text="No deductions recorded for this filter">
        <el-table-column label="Student" min-width="160">
          <template #default="{ row }">
            <div style="font-weight: 600">{{ row.studentName }}</div>
            <div class="muted" style="font-size: 12px">{{ row.studentNo }}</div>
          </template>
        </el-table-column>
        <el-table-column label="Class" min-width="165">
          <template #default="{ row }">{{ row.className }}</template>
        </el-table-column>
        <el-table-column label="Rule / category" min-width="200">
          <template #default="{ row }">
            <div style="font-weight: 600">{{ row.ruleName }}</div>
            <div class="muted" style="font-size: 12px">{{ row.categoryName }}</div>
          </template>
        </el-table-column>
        <el-table-column label="Points" width="90">
          <template #default="{ row }">{{ formatPoints(row.points) }}</template>
        </el-table-column>
        <el-table-column label="Reason" min-width="240" show-overflow-tooltip>
          <template #default="{ row }">{{ row.reason }}</template>
        </el-table-column>
        <el-table-column label="Evidence" width="130">
          <template #default="{ row }">
            <el-link v-if="row.evidenceUrl" type="primary" :href="row.evidenceUrl" target="_blank" rel="noopener">
              {{ row.evidenceName || 'View' }}
            </el-link>
            <span v-else class="muted">—</span>
          </template>
        </el-table-column>
        <el-table-column label="Recorded by" width="130">
          <template #default="{ row }">{{ row.recorderName }}</template>
        </el-table-column>
        <el-table-column label="Created" width="155">
          <template #default="{ row }">{{ formatDateTime(row.createdAt) }}</template>
        </el-table-column>
        <el-table-column label="Actions" width="90" fixed="right">
          <template #default="{ row }">
            <el-button link type="danger" :disabled="frozen" @click="remove(row)">Delete</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <el-dialog v-model="dialogVisible" title="Add deduction" width="620px" destroy-on-close>
      <el-form label-position="top">
        <el-form-item label="Term">
          <el-input :model-value="currentTerm?.name || ''" disabled />
        </el-form-item>
        <el-form-item label="Class">
          <el-input :model-value="currentClass?.name || ''" disabled />
        </el-form-item>
        <el-form-item label="Student" required>
          <el-select v-model="form.studentId" placeholder="Select a student" filterable style="width: 100%">
            <el-option
              v-for="student in students"
              :key="student.userId"
              :label="`${student.studentName} (${student.studentNo})`"
              :value="student.userId"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="Deduction category" required>
          <el-select v-model="form.categoryId" placeholder="Select the deduction category" style="width: 100%" @change="onCategoryChange">
            <el-option v-for="category in deductionCategories" :key="category.id" :label="category.name" :value="category.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="Rule" required>
          <el-select
            v-model="form.ruleId"
            placeholder="Select a deduction rule"
            style="width: 100%"
            :disabled="!form.categoryId"
            @change="onRuleChange"
          >
            <el-option
              v-for="rule in availableRules"
              :key="rule.id"
              :label="`${rule.name} · default ${formatPoints(rule.points)} pts`"
              :value="rule.id"
            />
          </el-select>
          <div v-if="selectedRule" class="muted" style="font-size: 12px; margin-top: 6px">
            Allowed range: {{ selectedRule.minPoints ?? '0' }}–{{ selectedRule.maxPoints ?? '∞' }} pts.
          </div>
        </el-form-item>
        <el-form-item label="Points" required>
          <el-input-number
            v-model="form.points"
            :min="0"
            :step="0.5"
            :precision="2"
            controls-position="right"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="Reason" required>
          <el-input
            v-model="form.reason"
            type="textarea"
            :rows="3"
            maxlength="1000"
            show-word-limit
            placeholder="Describe the violation and the supporting facts."
          />
        </el-form-item>
        <el-form-item label="Evidence (image or PDF, optional)">
          <div class="full-width">
            <el-upload
              v-if="!evidence"
              :show-file-list="false"
              accept=".jpg,.jpeg,.png,.gif,.webp,.pdf"
              :http-request="handleEvidenceUpload"
            >
              <el-button :loading="uploading">
                <el-icon><Upload /></el-icon>
                Upload evidence
              </el-button>
            </el-upload>
            <div v-if="evidence" class="attachment-box">
              <AttachmentPreview :url="evidence.url" :name="evidence.name" :type="evidence.type" />
              <div style="margin-top: 8px">
                <el-button size="small" @click="evidence = null">Remove evidence</el-button>
              </div>
            </div>
          </div>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">Cancel</el-button>
        <el-button type="primary" :loading="saving" @click="submit">Save deduction</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { listTerms } from '@/api/term'
import { listClasses, listClassStudents } from '@/api/org'
import { listCategories } from '@/api/category'
import { listRules } from '@/api/rule'
import { createDeduction, deleteDeduction, listDeductions } from '@/api/deduction'
import { uploadFile } from '@/api/file'
import AttachmentPreview from '@/components/AttachmentPreview.vue'
import { formatDateTime, formatPoints, termStatusLabel } from '@/utils/format'

const terms = ref([])
const classes = ref([])
const students = ref([])
const categories = ref([])
const rules = ref([])
const rows = ref([])
const loading = ref(false)
const saving = ref(false)
const uploading = ref(false)
const dialogVisible = ref(false)
const evidence = ref(null)

const filters = reactive({ termId: null, classId: null })
const form = reactive({ studentId: null, categoryId: null, ruleId: null, points: null, reason: '' })

const currentTerm = computed(() => terms.value.find((t) => t.id === filters.termId))
const currentClass = computed(() => classes.value.find((c) => c.id === filters.classId))
const frozen = computed(() => ['PUBLISHED', 'ARCHIVED'].includes(currentTerm.value?.status))
const deductionCategories = computed(() => categories.value.filter((c) => c.status === 'ACTIVE'))
const availableRules = computed(() =>
  rules.value.filter((r) => r.categoryId === form.categoryId && r.status === 'ACTIVE')
)
const selectedRule = computed(() => rules.value.find((r) => r.id === form.ruleId))
const totalPoints = computed(() => rows.value.reduce((sum, row) => sum + Number(row.points || 0), 0))
const addDisabled = computed(() => frozen.value || !filters.termId || !filters.classId)
const addDisabledReason = computed(() => (frozen.value ? 'The selected term is frozen' : 'Select a term and a class first'))

function pickDefaultTerm(list) {
  return list.find((t) => ['OPEN', 'REVIEW_L1', 'REVIEW_L2'].includes(t.status)) || list[0]
}

async function loadOptions() {
  const [termList, classList, categoryList, ruleList] = await Promise.all([
    listTerms(),
    listClasses(),
    listCategories({ type: 'DEDUCTION' }),
    listRules({ type: 'DEDUCTION', status: 'ACTIVE' })
  ])
  terms.value = termList
  classes.value = classList
  categories.value = categoryList
  rules.value = ruleList
  const preferred = pickDefaultTerm(termList)
  filters.termId = preferred?.id ?? null
  filters.classId = classList[0]?.id ?? null
}

async function loadStudents() {
  if (!filters.classId) {
    students.value = []
    return
  }
  students.value = await listClassStudents(filters.classId)
}

async function loadDeductions() {
  if (!filters.termId) {
    rows.value = []
    return
  }
  loading.value = true
  try {
    rows.value = await listDeductions({
      termId: filters.termId,
      classId: filters.classId || undefined
    })
  } finally {
    loading.value = false
  }
}

async function refresh() {
  await loadStudents()
  await loadDeductions()
}

async function handleClassChange() {
  await refresh()
}

function openCreate() {
  form.studentId = null
  form.categoryId = null
  form.ruleId = null
  form.points = null
  form.reason = ''
  evidence.value = null
  dialogVisible.value = true
}

function onCategoryChange() {
  form.ruleId = null
  form.points = null
}

function onRuleChange() {
  if (selectedRule.value) {
    form.points = Number(selectedRule.value.points)
  }
}

async function handleEvidenceUpload(options) {
  uploading.value = true
  try {
    const info = await uploadFile(options.file)
    evidence.value = info
    options.onSuccess?.(info)
    ElMessage.success('Evidence uploaded')
  } catch (error) {
    options.onError?.(error)
  } finally {
    uploading.value = false
  }
}

async function submit() {
  if (!form.studentId || !form.categoryId || !form.ruleId) {
    ElMessage.warning('Select a student, deduction category and rule')
    return
  }
  if (!form.reason || !form.reason.trim()) {
    ElMessage.warning('Reason is required')
    return
  }
  if (form.points === null || form.points === undefined) {
    ElMessage.warning('Points are required')
    return
  }
  saving.value = true
  try {
    await createDeduction({
      studentId: form.studentId,
      termId: filters.termId,
      categoryId: form.categoryId,
      ruleId: form.ruleId,
      points: form.points,
      reason: form.reason.trim(),
      evidenceUrl: evidence.value?.url || null,
      evidenceName: evidence.value?.name || null
    })
    ElMessage.success('Deduction recorded')
    dialogVisible.value = false
    await loadDeductions()
  } catch (error) {
    // Interceptor displays the server message.
  } finally {
    saving.value = false
  }
}

async function remove(row) {
  try {
    await ElMessageBox.confirm(
      `Delete this ${formatPoints(row.points)}-point deduction for ${row.studentName}?`,
      'Delete deduction',
      { type: 'warning', confirmButtonText: 'Delete', cancelButtonText: 'Cancel' }
    )
  } catch (error) {
    return
  }
  try {
    await deleteDeduction(row.id)
    ElMessage.success('Deduction deleted')
    await loadDeductions()
  } catch (error) {
    // Interceptor displays the server message.
  }
}

onMounted(async () => {
  await loadOptions()
  await refresh()
})
</script>
