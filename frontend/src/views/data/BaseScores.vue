<template>
  <div class="page">
    <div class="page-header">
      <div>
        <h1 class="page-title">Base Scores</h1>
        <p class="page-subtitle">Enter one score per student per base category, or import the whole class from the Excel template.</p>
      </div>
      <div class="toolbar" style="margin-bottom: 0">
        <el-button :loading="templateDownloading" :disabled="!filters.termId" @click="downloadTemplate">
          <el-icon><Download /></el-icon>
          Download template
        </el-button>
        <el-upload
          :show-file-list="false"
          accept=".xlsx"
          :http-request="handleImport"
          :disabled="!filters.termId || frozen"
        >
          <el-button type="primary" plain :loading="importing" :disabled="!filters.termId || frozen">
            <el-icon><Upload /></el-icon>
            Import Excel
          </el-button>
        </el-upload>
      </div>
    </div>

    <div class="toolbar">
      <el-select v-model="filters.termId" placeholder="Term" style="width: 230px" @change="loadScores">
        <el-option
          v-for="term in terms"
          :key="term.id"
          :label="`${term.name} · ${termStatusLabel(term.status)}`"
          :value="term.id"
        />
      </el-select>
      <el-select v-model="filters.classId" placeholder="Class" style="width: 260px" @change="loadScores">
        <el-option v-for="item in classes" :key="item.id" :label="item.name" :value="item.id" />
      </el-select>
      <el-button @click="loadScores">
        <el-icon><Refresh /></el-icon>
        Refresh
      </el-button>
      <div class="toolbar-spacer"></div>
      <span class="muted">
        Blank cells are not saved. Enter 0 to record a zero. Each save checks the category cap.
      </span>
    </div>

    <el-alert
      v-if="frozen"
      type="warning"
      show-icon
      :closable="false"
      title="This term is PUBLISHED or ARCHIVED. Base scores are read-only until the term is reopened."
      style="margin-bottom: 14px"
    />

    <div class="table-card">
      <el-table v-loading="loading" :data="grid" size="small" empty-text="No students or base categories for this class">
        <el-table-column label="Student No." width="130" fixed="left">
          <template #default="{ row }">{{ row.studentNo }}</template>
        </el-table-column>
        <el-table-column label="Name" width="150" fixed="left">
          <template #default="{ row }">{{ row.studentName }}</template>
        </el-table-column>
        <el-table-column
          v-for="category in categories"
          :key="category.id"
          min-width="155"
          align="center"
        >
          <template #header>
            <el-tooltip :content="`Max ${category.maxScore} · weight ${category.weight}`" placement="top">
              <span>{{ category.name }}</span>
            </el-tooltip>
          </template>
          <template #default="{ row }">
            <el-input-number
              v-model="row.scores[category.id]"
              :min="0"
              :max="Number(category.maxScore)"
              :step="1"
              :precision="2"
              :disabled="frozen"
              controls-position="right"
              size="small"
              style="width: 128px"
            />
          </template>
        </el-table-column>
        <el-table-column label="Actions" width="110" fixed="right">
          <template #default="{ row }">
            <el-button
              link
              type="primary"
              :loading="row.saving"
              :disabled="frozen || !row.studentId"
              @click="saveRow(row)"
            >
              Save row
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <el-dialog v-model="importVisible" title="Import result" width="620px">
      <el-alert
        v-if="importResult?.success > 0"
        type="success"
        :closable="false"
        show-icon
        :title="`${importResult.success} student row(s) imported successfully.`"
        style="margin-bottom: 14px"
      />
      <el-alert
        v-if="importResult?.failed?.length"
        type="warning"
        :closable="false"
        show-icon
        :title="`${importResult.failed.length} row(s) were not imported.`"
        style="margin-bottom: 14px"
      />
      <el-table v-if="importResult?.failed?.length" :data="importResult.failed" size="small" border>
        <el-table-column prop="row" label="Excel row" width="100" />
        <el-table-column prop="studentNo" label="Student No." width="150" />
        <el-table-column prop="message" label="Message" />
      </el-table>
      <el-empty
        v-else-if="importResult && importResult.success === 0"
        description="No scores were found in the workbook"
        :image-size="70"
      />
      <template #footer>
        <el-button type="primary" @click="importVisible = false">Close</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { listTerms } from '@/api/term'
import { listClasses } from '@/api/org'
import { listCategories } from '@/api/category'
import { downloadBaseTemplate, importBaseScores, listBaseScores, saveBaseScore } from '@/api/baseScore'
import { saveBlobResponse } from '@/utils/download'
import { formatPoints, termStatusLabel } from '@/utils/format'

const terms = ref([])
const classes = ref([])
const categories = ref([])
const grid = ref([])
const loading = ref(false)
const templateDownloading = ref(false)
const importing = ref(false)
const importVisible = ref(false)
const importResult = ref(null)

const filters = reactive({ termId: null, classId: null })

const currentTerm = computed(() => terms.value.find((t) => t.id === filters.termId))
const frozen = computed(() => ['PUBLISHED', 'ARCHIVED'].includes(currentTerm.value?.status))

function pickDefaultTerm(list) {
  return list.find((t) => ['OPEN', 'REVIEW_L1', 'REVIEW_L2'].includes(t.status)) || list[0]
}

async function loadOptions() {
  const [termList, classList, categoryList] = await Promise.all([
    listTerms(),
    listClasses(),
    listCategories({ type: 'BASE' })
  ])
  terms.value = termList
  classes.value = classList
  categories.value = categoryList
    .filter((c) => c.status === 'ACTIVE')
    .sort((a, b) => (a.sortOrder ?? 0) - (b.sortOrder ?? 0))
  const preferred = pickDefaultTerm(termList)
  filters.termId = preferred?.id ?? null
  filters.classId = classList[0]?.id ?? null
}

function buildGrid(rows) {
  const map = new Map()
  for (const row of rows) {
    if (!map.has(row.studentId)) {
      map.set(row.studentId, {
        studentId: row.studentId,
        studentNo: row.studentNo,
        studentName: row.studentName,
        className: row.className,
        scores: {},
        original: {},
        saving: false
      })
    }
    map.get(row.studentId).scores[row.categoryId] = row.score
  }
  for (const student of map.values()) {
    student.original = { ...student.scores }
  }
  return Array.from(map.values()).sort((a, b) => String(a.studentNo).localeCompare(String(b.studentNo)))
}

async function loadScores() {
  if (!filters.termId || !filters.classId) {
    grid.value = []
    return
  }
  loading.value = true
  try {
    const rows = await listBaseScores({ termId: filters.termId, classId: filters.classId })
    grid.value = buildGrid(rows || [])
  } finally {
    loading.value = false
  }
}

function changedEntries(row) {
  const entries = []
  for (const category of categories.value) {
    const current = row.scores[category.id]
    const original = row.original[category.id]
    if (current === null || current === undefined) continue
    if (original === null || original === undefined || Number(current) !== Number(original)) {
      entries.push({ categoryId: category.id, score: current })
    }
  }
  return entries
}

async function saveRow(row) {
  if (!filters.termId) return
  const entries = changedEntries(row)
  if (entries.length === 0) {
    ElMessage.info('No changed scores in this row')
    return
  }
  row.saving = true
  try {
    for (const entry of entries) {
      await saveBaseScore({
        studentId: row.studentId,
        termId: filters.termId,
        categoryId: entry.categoryId,
        score: entry.score
      })
      row.original[entry.categoryId] = entry.score
    }
    ElMessage.success(`Saved ${entries.length} score(s) for ${row.studentName}`)
  } catch (error) {
    // Interceptor displays the server message; already-saved cells keep their new original value.
  } finally {
    row.saving = false
  }
}

async function downloadTemplate() {
  templateDownloading.value = true
  try {
    const response = await downloadBaseTemplate({ termId: filters.termId, classId: filters.classId || undefined })
    saveBlobResponse(response, `base_scores_template_${filters.termId}.xlsx`)
  } finally {
    templateDownloading.value = false
  }
}

async function handleImport(options) {
  importing.value = true
  try {
    const result = await importBaseScores(filters.termId, options.file)
    importResult.value = result
    importVisible.value = true
    options.onSuccess?.(result)
    await loadScores()
  } catch (error) {
    options.onError?.(error)
  } finally {
    importing.value = false
  }
}

onMounted(async () => {
  await loadOptions()
  await loadScores()
})
</script>

<style scoped>
:deep(.el-input-number .el-input__wrapper) {
  padding-left: 8px;
  padding-right: 8px;
}
</style>
