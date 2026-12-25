<template>
  <div class="page">
    <div class="page-header">
      <div>
        <h1 class="page-title">My Result</h1>
        <p class="page-subtitle">Your final score, class and major rank, and the full itemised breakdown with raw and capped category values.</p>
      </div>
      <div class="toolbar" style="margin-bottom: 0">
        <el-select v-model="termId" placeholder="Term" style="width: 230px" @change="loadResult">
          <el-option
            v-for="term in terms"
            :key="term.id"
            :label="`${term.name} · ${termStatusLabel(term.status)}`"
            :value="term.id"
          />
        </el-select>
        <el-button :disabled="!result" :loading="exporting" @click="exportReport">
          <el-icon><Download /></el-icon>
          Export my report
        </el-button>
      </div>
    </div>

    <div v-loading="loading">
      <template v-if="result">
        <div class="result-hero">
          <div>
            <div class="hero-label">Final score</div>
            <div class="hero-score">{{ formatScore(result.finalScore) }}</div>
            <div class="hero-sub">{{ result.studentName }} · {{ result.studentNo }} · {{ result.className }}</div>
          </div>
          <div class="hero-ranks">
            <div class="rank-box">
              <div class="rank-label">Class rank</div>
              <div class="rank-value">{{ result.classRank }}</div>
            </div>
            <div class="rank-box">
              <div class="rank-label">Major rank</div>
              <div class="rank-value">{{ result.majorRank }}</div>
            </div>
          </div>
        </div>

        <div class="stat-grid">
          <div class="stat-card">
            <div class="stat-label">Base total</div>
            <div class="stat-value">{{ formatScore(result.baseTotal) }}</div>
            <div class="stat-hint">Weighted base categories with caps</div>
          </div>
          <div class="stat-card">
            <div class="stat-label">Bonus total</div>
            <div class="stat-value">{{ formatScore(result.bonusTotal) }}</div>
            <div class="stat-hint">Approved bonus points with caps</div>
          </div>
          <div class="stat-card">
            <div class="stat-label">Deduction</div>
            <div class="stat-value">{{ formatScore(result.deductionTotal) }}</div>
            <div class="stat-hint">Confirmed deduction records</div>
          </div>
          <div class="stat-card">
            <div class="stat-label">Term</div>
            <div class="stat-value" style="font-size: 20px">{{ result.termName }}</div>
            <div class="stat-hint">Calculated {{ formatDateTime(result.calculatedAt) }}</div>
          </div>
        </div>

        <div class="midterm-highlight">
          <span class="midterm-pill">CR-6A</span>
          <span>
            <strong>Category point cap</strong> — raw totals, the configured cap and the effective capped value are shown
            together. The capped columns are amber; rows are shaded when the cap limits the raw total.
          </span>
        </div>

        <div class="table-card">
          <el-table :data="result.breakdown" size="default" empty-text="No breakdown data" :row-class-name="breakdownRowClass">
            <el-table-column label="Category" min-width="175">
              <template #default="{ row }">{{ row.categoryName }}</template>
            </el-table-column>
            <el-table-column label="Type" width="110">
              <template #default="{ row }">
                <el-tag :type="categoryTypeType(row.type)" effect="plain" size="small">{{ categoryTypeLabel(row.type) }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column label="Base (raw)" width="95" align="right">
              <template #default="{ row }">{{ formatScore(row.base) }}</template>
            </el-table-column>
            <el-table-column label="Approved bonus (raw)" width="135" align="right">
              <template #default="{ row }">{{ row.type === 'BONUS' ? formatScore(row.bonus) : '—' }}</template>
            </el-table-column>
            <el-table-column label="Deduction" width="100" align="right">
              <template #default="{ row }">{{ row.type === 'DEDUCTION' ? formatScore(row.deduction) : '—' }}</template>
            </el-table-column>
            <el-table-column label="Cap" width="80" align="right">
              <template #default="{ row }">
                <span v-if="row.cap !== null && row.cap !== undefined" class="cap-value">{{ formatScore(row.cap) }}</span>
                <span v-else>—</span>
              </template>
            </el-table-column>
            <el-table-column label="Capped" width="130" align="right">
              <template #default="{ row }">
                <template v-if="row.capped !== null && row.capped !== undefined">
                  <span class="capped-value" :class="{ 'is-binding': isCapBinding(row) }">{{ formatScore(row.capped) }}</span>
                  <el-tag v-if="isCapBinding(row)" type="warning" size="small" effect="plain" round class="cap-tag">cap</el-tag>
                </template>
                <span v-else>—</span>
              </template>
            </el-table-column>
            <el-table-column label="Weight" width="85" align="right">
              <template #default="{ row }">{{ row.weight === null || row.weight === undefined ? '—' : formatScore(row.weight) }}</template>
            </el-table-column>
            <el-table-column label="Contribution" width="115" align="right">
              <template #default="{ row }">
                <span :style="{ color: Number(row.contribution) < 0 ? '#d94848' : '#1f2a44', fontWeight: 600 }">
                  {{ formatScore(row.contribution) }}
                </span>
              </template>
            </el-table-column>
          </el-table>
          <div class="formula-note">
            Final score = base total + bonus total − deduction total, never below 0.
            Raw sums are shown in the Base / Approved bonus columns; Capped = min(raw sum, cap) for BASE and BONUS categories.
            Caps and weights come from the active category configuration. Ties are broken by base total, then student ID.
          </div>
        </div>
      </template>
      <div v-else class="panel">
        <el-empty description="No result has been calculated for this term yet">
          <el-button @click="router.push('/student/applications')">Go to My Applications</el-button>
        </el-empty>
      </div>
    </div>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { listTerms } from '@/api/term'
import { getMyResult } from '@/api/result'
import { downloadStudentReport } from '@/api/export'
import { saveBlobResponse } from '@/utils/download'
import {
  categoryTypeLabel,
  categoryTypeType,
  formatDateTime,
  formatScore,
  termStatusLabel
} from '@/utils/format'

const auth = useAuthStore()
const router = useRouter()
const terms = ref([])
const termId = ref(null)
const result = ref(null)
const loading = ref(false)
const exporting = ref(false)

async function loadTerms() {
  terms.value = await listTerms()
  const preferred = terms.value.find((t) => (t.resultCount || 0) > 0) || terms.value[0]
  termId.value = preferred?.id ?? null
}

async function loadResult() {
  if (!termId.value) {
    result.value = null
    return
  }
  loading.value = true
  try {
    result.value = await getMyResult({ termId: termId.value }, { silent: true }).catch(() => null)
  } finally {
    loading.value = false
  }
}

function isCapBinding(row) {
  return row &&
    row.type !== 'DEDUCTION' &&
    row.cap !== null && row.cap !== undefined &&
    row.raw !== null && row.raw !== undefined &&
    Number(row.raw) > Number(row.cap)
}

function breakdownRowClass({ row }) {
  return isCapBinding(row) ? 'cap-binding-row' : ''
}

async function exportReport() {
  if (!termId.value || !auth.user?.id) return
  exporting.value = true
  try {
    const response = await downloadStudentReport(auth.user.id, { termId: termId.value })
    saveBlobResponse(response, `report_${auth.user.studentNo || 'student'}.xlsx`)
  } finally {
    exporting.value = false
  }
}

onMounted(async () => {
  await loadTerms()
  await loadResult()
})
</script>

<style scoped>
.result-hero {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 24px;
  padding: 24px 28px;
  margin-bottom: 18px;
  border-radius: 16px;
  color: #fff;
  background:
    radial-gradient(circle at 85% 25%, rgba(255, 255, 255, 0.18), transparent 34%),
    linear-gradient(135deg, #1c3565 0%, #2f6fed 100%);
  box-shadow: 0 16px 42px rgba(47, 111, 237, 0.24);
}
.hero-label {
  color: #cfe0ff;
  font-size: 12px;
  text-transform: uppercase;
  letter-spacing: 0.06em;
}
.hero-score {
  margin: 4px 0;
  font-size: 46px;
  font-weight: 800;
  line-height: 1.1;
}
.hero-sub {
  color: #d7e5ff;
  font-size: 13px;
}
.hero-ranks {
  display: flex;
  gap: 12px;
}
.rank-box {
  min-width: 108px;
  padding: 14px 16px;
  border-radius: 12px;
  background: rgba(255, 255, 255, 0.12);
  text-align: center;
  backdrop-filter: blur(4px);
}
.rank-label {
  color: #d7e5ff;
  font-size: 12px;
}
.rank-value {
  margin-top: 4px;
  font-size: 28px;
  font-weight: 800;
}
.formula-note {
  margin-top: 12px;
  color: var(--app-muted);
  font-size: 12px;
  line-height: 1.6;
}
.cap-value {
  color: #2457bd;
  font-weight: 650;
}
.capped-value {
  color: #b45309;
  font-weight: 700;
}
.capped-value.is-binding {
  color: #b42318;
}
.cap-tag {
  margin-left: 5px;
  vertical-align: 1px;
}
:deep(.el-table__row.cap-binding-row > td.el-table__cell) {
  background-color: #fff3d6 !important;
}
</style>
