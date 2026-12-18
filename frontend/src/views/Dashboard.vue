<template>
  <div class="page">
    <div class="page-header">
      <div>
        <h1 class="page-title">{{ isStudent ? 'Student Dashboard' : 'Evaluation Dashboard' }}</h1>
        <p class="page-subtitle">
          <template v-if="isStudent">
            Welcome back, {{ auth.user?.realName }}. Track your bonus applications and your personal result.
          </template>
          <template v-else>
            Scoped statistics for {{ auth.user?.realName }} ({{ roleLabel(auth.user?.role) }}).
          </template>
        </p>
      </div>
      <div class="toolbar" style="margin-bottom: 0">
        <el-select
          v-model="selectedTermId"
          placeholder="Select term"
          style="width: 260px"
          :loading="termsLoading"
          @change="loadDashboard"
        >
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
      </div>
    </div>

    <template v-if="isStudent">
      <div class="stat-grid">
        <div class="stat-card">
          <div class="stat-label">Pending applications</div>
          <div class="stat-value">{{ studentCounts.pending }}</div>
          <div class="stat-hint">Tier 1 or tier 2 review in progress</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">Approved</div>
          <div class="stat-value">{{ studentCounts.approved }}</div>
          <div class="stat-hint">Frozen by the advisor</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">Returned for revision</div>
          <div class="stat-value">{{ studentCounts.returned }}</div>
          <div class="stat-hint">Edit and resubmit from My Applications</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">Final score</div>
          <div class="stat-value">
            {{ studentResult ? formatScore(studentResult.finalScore) : '—' }}
          </div>
          <div class="stat-hint">
            <template v-if="studentResult">
              Class rank {{ studentResult.classRank }} · Major rank {{ studentResult.majorRank }}
            </template>
            <template v-else>Not calculated for this term yet</template>
          </div>
        </div>
      </div>

      <div class="panel" v-if="selectedTerm">
        <div class="student-banner">
          <div>
            <div class="banner-title">{{ selectedTerm.name }}</div>
            <div class="banner-sub">
              <template v-if="selectedTerm.status === 'OPEN'">
                The term is open. You can submit a new bonus application.
              </template>
              <template v-else>
                Review has started, so new applications are closed. Returned applications can be resubmitted while the term is in an active review stage.
              </template>
            </div>
          </div>
          <div class="banner-actions">
            <el-button type="primary" @click="router.push('/student/applications')">
              My Applications
            </el-button>
            <el-button @click="router.push('/student/result')">My Result</el-button>
            <el-button @click="router.push('/ranking')">Class Ranking</el-button>
          </div>
        </div>
      </div>

      <div class="panel">
        <h2 class="panel-title">Recent applications</h2>
        <el-table v-loading="studentLoading" :data="studentApps.slice(0, 6)" size="default" empty-text="No applications for this term yet">
          <el-table-column label="Award item" min-width="200">
            <template #default="{ row }">
              <div style="font-weight: 600">{{ row.ruleName }}</div>
              <div class="muted" style="font-size: 12px">{{ row.categoryName }}</div>
            </template>
          </el-table-column>
          <el-table-column label="Requested" width="100">
            <template #default="{ row }">{{ formatPoints(row.appliedPoints) }}</template>
          </el-table-column>
          <el-table-column label="Awarded" width="100">
            <template #default="{ row }">{{ formatPoints(row.awardedPoints) }}</template>
          </el-table-column>
          <el-table-column label="Status" width="130">
            <template #default="{ row }"><StatusTag :status="row.status" /></template>
          </el-table-column>
          <el-table-column label="Submitted" width="160">
            <template #default="{ row }">{{ formatDateTime(row.submittedAt) }}</template>
          </el-table-column>
          <el-table-column label="" width="80" align="right">
            <template #default="{ row }">
              <el-button link type="primary" @click="router.push(`/student/applications/${row.id}`)">View</el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </template>

    <template v-else>
      <div class="stat-grid" v-if="stats">
        <div class="stat-card">
          <div class="stat-label">Tier-1 pending</div>
          <div class="stat-value">{{ stats.applicationStatusCounts?.PENDING_L1 ?? 0 }}</div>
          <div class="stat-hint">Awaiting the class representative</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">Tier-2 pending</div>
          <div class="stat-value">{{ stats.applicationStatusCounts?.PENDING_L2 ?? 0 }}</div>
          <div class="stat-hint">Awaiting the advisor</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">Approved</div>
          <div class="stat-value">{{ stats.applicationStatusCounts?.APPROVED ?? 0 }}</div>
          <div class="stat-hint">Included in bonus totals</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">Average final score</div>
          <div class="stat-value">{{ formatScore(stats.averageScore) }}</div>
          <div class="stat-hint">{{ stats.resultCount }} calculated results</div>
        </div>
      </div>

      <div v-loading="loading">
        <div class="panel">
          <h2 class="panel-title">Score distribution by class</h2>
          <div ref="barRef" class="chart-box"></div>
        </div>
        <div class="chart-grid">
          <div class="panel">
            <h2 class="panel-title">Approved bonus points by category</h2>
            <div ref="pieRef" class="chart-box"></div>
          </div>
          <div class="panel">
            <h2 class="panel-title">Application status funnel</h2>
            <div ref="funnelRef" class="chart-box"></div>
          </div>
        </div>
      </div>
    </template>
  </div>
</template>

<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import * as echarts from 'echarts'
import { useAuthStore } from '@/stores/auth'
import { listTerms } from '@/api/term'
import { listMyApplications } from '@/api/application'
import { getMyResult } from '@/api/result'
import { getStatsOverview } from '@/api/stats'
import StatusTag from '@/components/StatusTag.vue'
import {
  appStatusLabel,
  formatDateTime,
  formatPoints,
  formatScore,
  roleLabel,
  termStatusLabel,
  termStatusType
} from '@/utils/format'

const auth = useAuthStore()
const router = useRouter()
const isStudent = computed(() => auth.isStudent)

const terms = ref([])
const termsLoading = ref(false)
const selectedTermId = ref(null)
const stats = ref(null)
const loading = ref(false)
const studentLoading = ref(false)
const studentApps = ref([])
const studentResult = ref(null)

const barRef = ref()
const pieRef = ref()
const funnelRef = ref()
let barChart = null
let pieChart = null
let funnelChart = null

const selectedTerm = computed(() => terms.value.find((t) => t.id === selectedTermId.value))
const studentCounts = computed(() => {
  const counts = { pending: 0, approved: 0, returned: 0, rejected: 0 }
  for (const app of studentApps.value) {
    if (app.status.startsWith('PENDING')) counts.pending++
    else if (app.status === 'APPROVED') counts.approved++
    else if (app.status.startsWith('RETURNED')) counts.returned++
    else if (app.status.startsWith('REJECTED')) counts.rejected++
  }
  return counts
})

function pickDefaultTerm(list) {
  return (
    list.find((t) => ['OPEN', 'REVIEW_L1', 'REVIEW_L2'].includes(t.status)) ||
    list[0]
  )
}

async function loadTerms() {
  termsLoading.value = true
  try {
    terms.value = await listTerms()
    const preferred = pickDefaultTerm(terms.value)
    selectedTermId.value = preferred?.id ?? null
  } finally {
    termsLoading.value = false
  }
  await loadDashboard()
}

async function loadDashboard() {
  if (!selectedTermId.value) return
  if (isStudent.value) {
    await loadStudentData()
  } else {
    await loadStats()
  }
}

async function loadStudentData() {
  studentLoading.value = true
  try {
    const [page, result] = await Promise.all([
      listMyApplications({ termId: selectedTermId.value, page: 1, size: 100 }),
      getMyResult({ termId: selectedTermId.value }, { silent: true }).catch(() => null)
    ])
    studentApps.value = page.records || []
    studentResult.value = result
  } finally {
    studentLoading.value = false
  }
}

async function loadStats() {
  loading.value = true
  try {
    stats.value = await getStatsOverview({ termId: selectedTermId.value })
    await nextTick()
    renderCharts()
  } finally {
    loading.value = false
  }
}

function renderCharts() {
  if (!stats.value || isStudent.value) return
  const colors = ['#8fb8ff', '#5b8ff9', '#36cfc9', '#ffc069', '#ff7a45']
  if (barRef.value) {
    barChart = barChart || echarts.init(barRef.value)
    const classes = stats.value.scoreDistribution || []
    const labels = stats.value.scoreBucketLabels || []
    barChart.setOption(
      {
        tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
        legend: { top: 0, textStyle: { color: '#5b6780' } },
        grid: { left: 42, right: 18, top: 44, bottom: 34 },
        xAxis: {
          type: 'category',
          data: classes.map((c) => c.className),
          axisLabel: { interval: 0, color: '#5b6780', width: 170, overflow: 'truncate' },
          axisLine: { lineStyle: { color: '#d8e0ee' } }
        },
        yAxis: {
          type: 'value',
          minInterval: 1,
          splitLine: { lineStyle: { color: '#eef2f8' } },
          axisLabel: { color: '#8894ab' }
        },
        series: labels.map((label, index) => ({
          name: label,
          type: 'bar',
          stack: 'score',
          barMaxWidth: 44,
          data: classes.map((c) => c.buckets?.[index] ?? 0),
          itemStyle: { color: colors[index % colors.length], borderRadius: [0, 0, 0, 0] }
        }))
      },
      true
    )
  }
  if (pieRef.value) {
    pieChart = pieChart || echarts.init(pieRef.value)
    const data = (stats.value.bonusByCategory || []).map((item) => ({
      name: item.categoryName,
      value: Number(item.points || 0)
    }))
    pieChart.setOption(
      {
        title:
          data.length === 0
            ? {
                text: 'No approved bonus points yet',
                left: 'center',
                top: 'middle',
                textStyle: { color: '#9aa5b8', fontSize: 13, fontWeight: 'normal' }
              }
            : undefined,
        tooltip: { trigger: 'item', formatter: '{b}: {c} pts ({d}%)' },
        legend: { bottom: 0, textStyle: { color: '#5b6780' } },
        series: [
          {
            type: 'pie',
            radius: ['42%', '68%'],
            center: ['50%', '46%'],
            avoidLabelOverlap: true,
            itemStyle: { borderRadius: 6, borderColor: '#fff', borderWidth: 2 },
            label: { formatter: '{b}\n{c} pts' },
            data
          }
        ]
      },
      true
    )
  }
  if (funnelRef.value) {
    funnelChart = funnelChart || echarts.init(funnelRef.value)
    const data = (stats.value.statusFunnel || []).map((item) => ({
      name: appStatusLabel(item.status),
      value: item.count
    }))
    funnelChart.setOption(
      {
        tooltip: { trigger: 'item', formatter: '{b}: {c}' },
        series: [
          {
            type: 'funnel',
            left: '8%',
            right: '8%',
            top: 16,
            bottom: 12,
            minSize: '20%',
            maxSize: '88%',
            sort: 'none',
            gap: 3,
            label: { show: true, position: 'inside', formatter: '{b}\n{c}', color: '#fff' },
            itemStyle: { borderColor: '#fff', borderWidth: 1 },
            data
          }
        ]
      },
      true
    )
  }
}

function handleResize() {
  barChart?.resize()
  pieChart?.resize()
  funnelChart?.resize()
}

onMounted(async () => {
  window.addEventListener('resize', handleResize)
  await loadTerms()
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
  barChart?.dispose()
  pieChart?.dispose()
  funnelChart?.dispose()
})
</script>

<style scoped>
.student-banner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;
}
.banner-title {
  font-size: 17px;
  font-weight: 700;
}
.banner-sub {
  color: var(--app-muted);
  margin-top: 6px;
  font-size: 13px;
  line-height: 1.6;
}
.banner-actions {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}
</style>
