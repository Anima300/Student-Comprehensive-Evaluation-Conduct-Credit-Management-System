<template>
  <div class="page">
    <div class="page-header">
      <div>
        <h1 class="page-title">Ranking</h1>
        <p class="page-subtitle">Deterministic class and major rankings from the stored calculation results.</p>
      </div>
      <div class="toolbar" style="margin-bottom: 0">
        <el-select v-model="filters.termId" placeholder="Term" style="width: 230px" @change="loadRanking">
          <el-option
            v-for="term in terms"
            :key="term.id"
            :label="`${term.name} · ${termStatusLabel(term.status)}`"
            :value="term.id"
          />
        </el-select>
        <el-tag v-if="selectedTerm" :type="termStatusType(selectedTerm.status)" effect="light" round>
          {{ termStatusLabel(selectedTerm.status) }}
        </el-tag>
        <el-button v-if="canCalculate" type="primary" :loading="calculating" @click="calculate">
          <el-icon><Refresh /></el-icon>
          Calculate results
        </el-button>
        <el-button v-if="canPublish" type="success" :loading="publishing" @click="publish">
          Publish results
        </el-button>
      </div>
    </div>

    <div class="toolbar">
      <el-radio-group v-if="canUseMajor" v-model="filters.mode" @change="onModeChange">
        <el-radio-button :value="'class'">Class ranking</el-radio-button>
        <el-radio-button :value="'major'">Major ranking</el-radio-button>
      </el-radio-group>
      <el-select
        v-if="filters.mode === 'class'"
        v-model="filters.classId"
        placeholder="Class"
        style="width: 260px"
        @change="loadRanking"
      >
        <el-option v-for="item in classes" :key="item.id" :label="item.name" :value="item.id" />
      </el-select>
      <el-select
        v-else
        v-model="filters.majorId"
        placeholder="Major"
        style="width: 240px"
        @change="loadRanking"
      >
        <el-option v-for="item in majors" :key="item.id" :label="item.name" :value="item.id" />
      </el-select>
      <el-button @click="loadRanking">
        <el-icon><Refresh /></el-icon>
        Refresh
      </el-button>
      <div class="toolbar-spacer"></div>
      <el-button
        v-if="filters.mode === 'class' && canExport"
        :loading="exporting"
        @click="exportRanking"
      >
        <el-icon><Download /></el-icon>
        Export class ranking
      </el-button>
    </div>

    <el-alert
      v-if="selectedTerm && selectedTerm.status === 'OPEN'"
      type="info"
      show-icon
      :closable="false"
      title="The term is still open for submissions. Results appear after review closes and the administrator calculates them."
      style="margin-bottom: 14px"
    />
    <el-alert
      v-else-if="selectedTerm && selectedTerm.status === 'REVIEW_L2' && auth.isAdmin"
      type="warning"
      show-icon
      :closable="false"
      title="Tier-2 review is open. Use 'Calculate results' when all pending applications have been decided."
      style="margin-bottom: 14px"
    />

    <div class="table-card">
      <el-table v-loading="loading" :data="rows" size="default" empty-text="No calculated results for this term">
        <el-table-column label="Rank" width="80" align="center">
          <template #default="{ row }">
            <span class="rank-badge" :class="{ top: row.rank <= 3 }">{{ row.rank }}</span>
          </template>
        </el-table-column>
        <el-table-column label="Student No." width="135">
          <template #default="{ row }">{{ row.studentNo }}</template>
        </el-table-column>
        <el-table-column label="Name" min-width="140">
          <template #default="{ row }">
            <span style="font-weight: 600">{{ row.studentName }}</span>
          </template>
        </el-table-column>
        <el-table-column label="Class" min-width="185">
          <template #default="{ row }">{{ row.className }}</template>
        </el-table-column>
        <el-table-column label="Base total" width="120" align="right">
          <template #default="{ row }">{{ formatScore(row.baseTotal) }}</template>
        </el-table-column>
        <el-table-column label="Bonus total" width="120" align="right">
          <template #default="{ row }">{{ formatScore(row.bonusTotal) }}</template>
        </el-table-column>
        <el-table-column label="Deduction" width="110" align="right">
          <template #default="{ row }">{{ formatScore(row.deductionTotal) }}</template>
        </el-table-column>
        <el-table-column label="Final score" width="130" align="right">
          <template #default="{ row }">
            <span style="font-weight: 700">{{ formatScore(row.finalScore) }}</span>
          </template>
        </el-table-column>
      </el-table>
      <div class="tie-note">
        Tie-break rule (screen and Excel export): final score (desc) → base total (desc) → student ID (asc).
        <span v-if="filters.mode === 'major' && auth.isAdvisor">
          For an advisor, rows are restricted to advised classes; the major-rank values remain the full-major ranks.
        </span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useAuthStore } from '@/stores/auth'
import { listTerms } from '@/api/term'
import { listClasses, listMajors } from '@/api/org'
import { calculateResults, getRanking } from '@/api/result'
import { changeTermStatus } from '@/api/term'
import { downloadRanking } from '@/api/export'
import { saveBlobResponse } from '@/utils/download'
import { formatScore, termStatusLabel, termStatusType } from '@/utils/format'

const auth = useAuthStore()
const terms = ref([])
const classes = ref([])
const majors = ref([])
const rows = ref([])
const loading = ref(false)
const calculating = ref(false)
const publishing = ref(false)
const exporting = ref(false)

const filters = reactive({ termId: null, mode: 'class', classId: null, majorId: null })
const selectedTerm = computed(() => terms.value.find((t) => t.id === filters.termId))
const canUseMajor = computed(() => auth.isAdmin || auth.isAdvisor)
const canExport = computed(() => ['ADMIN', 'ADVISOR', 'REP'].includes(auth.role))
const canCalculate = computed(() => auth.isAdmin && selectedTerm.value?.status === 'REVIEW_L2')
const canPublish = computed(() => auth.isAdmin && selectedTerm.value?.status === 'CALCULATED')

function pickDefaultTerm(list) {
  return (
    list.find((t) => ['OPEN', 'REVIEW_L1', 'REVIEW_L2'].includes(t.status) && (t.resultCount || 0) > 0) ||
    list.find((t) => (t.resultCount || 0) > 0) ||
    list.find((t) => ['OPEN', 'REVIEW_L1', 'REVIEW_L2'].includes(t.status)) ||
    list[0]
  )
}

async function loadOptions() {
  const [termList, classList, majorList] = await Promise.all([
    listTerms(),
    listClasses(),
    listMajors()
  ])
  terms.value = termList
  classes.value = classList
  majors.value = majorList
  const preferred = pickDefaultTerm(termList)
  filters.termId = preferred?.id ?? null
  filters.classId = classList[0]?.id ?? null
  filters.majorId = majorList[0]?.id ?? null
}

async function loadRanking() {
  if (!filters.termId) {
    rows.value = []
    return
  }
  if (filters.mode === 'class' && !filters.classId) {
    rows.value = []
    return
  }
  if (filters.mode === 'major' && !filters.majorId) {
    rows.value = []
    return
  }
  loading.value = true
  try {
    const params = { termId: filters.termId }
    if (filters.mode === 'class') params.classId = filters.classId
    else params.majorId = filters.majorId
    rows.value = await getRanking(params)
  } finally {
    loading.value = false
  }
}

function onModeChange() {
  loadRanking()
}

async function refreshTerms() {
  terms.value = await listTerms()
}

async function calculate() {
  if (!filters.termId) return
  calculating.value = true
  try {
    await calculateResults(filters.termId)
    ElMessage.success('Results calculated. Rankings and breakdowns are now available.')
    await refreshTerms()
    await loadRanking()
  } catch (error) {
    // Interceptor displays the server message.
  } finally {
    calculating.value = false
  }
}

async function publish() {
  if (!filters.termId) return
  try {
    await ElMessageBox.confirm(
      'Publishing freezes this term. Submissions, reviews and base/deduction edits will be blocked until it is reopened.',
      'Publish results',
      { type: 'warning', confirmButtonText: 'Publish', cancelButtonText: 'Cancel' }
    )
  } catch (error) {
    return
  }
  publishing.value = true
  try {
    await changeTermStatus(filters.termId, 'PUBLISHED')
    ElMessage.success('Term published. Results are now frozen.')
    await refreshTerms()
    await loadRanking()
  } catch (error) {
    // Interceptor displays the server message.
  } finally {
    publishing.value = false
  }
}

async function exportRanking() {
  if (!filters.termId || !filters.classId) return
  exporting.value = true
  try {
    const response = await downloadRanking({ termId: filters.termId, classId: filters.classId })
    saveBlobResponse(response, 'ranking.xlsx')
  } finally {
    exporting.value = false
  }
}

onMounted(async () => {
  await loadOptions()
  await loadRanking()
})
</script>

<style scoped>
.rank-badge {
  display: inline-flex;
  width: 30px;
  height: 30px;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  background: #eef3fc;
  color: #51617f;
  font-weight: 700;
  font-size: 13px;
}
.rank-badge.top {
  background: linear-gradient(135deg, #ffe7b8, #ffc96b);
  color: #7d4b00;
}
.tie-note {
  margin-top: 12px;
  color: var(--app-muted);
  font-size: 12px;
  line-height: 1.6;
}
</style>
