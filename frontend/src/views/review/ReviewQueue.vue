<template>
  <div class="page">
    <div class="page-header">
      <div>
        <h1 class="page-title">Review Queue</h1>
        <p class="page-subtitle">
          Tier 1 is handled by the class representative; tier 2 by the advisor. Every decision is recorded in the review and audit logs.
        </p>
      </div>
      <div class="toolbar" style="margin-bottom: 0">
        <el-select v-model="filters.termId" placeholder="Term" style="width: 230px" @change="handleTermChange">
          <el-option
            v-for="term in terms"
            :key="term.id"
            :label="`${term.name} · ${termStatusLabel(term.status)}`"
            :value="term.id"
          />
        </el-select>
        <el-radio-group v-model="tier" @change="handleTierChange">
          <el-radio-button :value="1" :disabled="!canUseTier(1)">Tier 1 · Class Rep</el-radio-button>
          <el-radio-button :value="2" :disabled="!canUseTier(2)">Tier 2 · Advisor</el-radio-button>
        </el-radio-group>
      </div>
    </div>

    <div class="stat-grid">
      <div class="stat-card">
        <div class="stat-label">Tier-1 pending</div>
        <div class="stat-value">{{ stats.tier1Pending ?? 0 }}</div>
        <div class="stat-hint">In my visible classes</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">Tier-2 pending</div>
        <div class="stat-value">{{ stats.tier2Pending ?? 0 }}</div>
        <div class="stat-hint">In my visible classes</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">Returned</div>
        <div class="stat-value">{{ stats.returned ?? 0 }}</div>
        <div class="stat-hint">Waiting for the student to revise</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">Approved</div>
        <div class="stat-value">{{ stats.approved ?? 0 }}</div>
        <div class="stat-hint">Frozen by tier 2</div>
      </div>
    </div>

    <el-alert
      v-if="stageBlockedMessage"
      :title="stageBlockedMessage"
      type="warning"
      show-icon
      :closable="false"
      style="margin-bottom: 14px"
    />

    <div class="toolbar">
      <el-select v-model="filters.status" placeholder="Pending (current tier)" clearable style="width: 200px" @change="handleSearch">
        <el-option label="Pending (current tier)" value="" />
        <el-option v-for="item in statusOptions" :key="item.value" :label="item.label" :value="item.value" />
      </el-select>
      <el-input
        v-model="filters.keyword"
        placeholder="Search student, award item or reason"
        clearable
        style="width: 280px"
        @keyup.enter="handleSearch"
        @clear="handleSearch"
      >
        <template #prefix><el-icon><Search /></el-icon></template>
      </el-input>
      <el-button @click="handleSearch">Search</el-button>
      <div class="toolbar-spacer"></div>
      <span class="muted" v-if="selectedRows.length">{{ selectedRows.length }} selected</span>
      <el-button
        type="success"
        :disabled="selectedRows.length === 0 || !canBatchApprove"
        @click="batchVisible = true"
      >
        Batch approve
      </el-button>
    </div>

    <div class="table-card">
      <el-table
        ref="tableRef"
        v-loading="loading"
        :data="rows"
        size="default"
        row-key="id"
        empty-text="No applications in this queue"
        @selection-change="handleSelectionChange"
      >
        <el-table-column type="selection" width="46" :selectable="isActionable" />
        <el-table-column label="Student" min-width="190">
          <template #default="{ row }">
            <div style="font-weight: 600">{{ row.studentName }}</div>
            <div class="muted" style="font-size: 12px">{{ row.studentNo }} · {{ row.className }}</div>
          </template>
        </el-table-column>
        <el-table-column label="Award item" min-width="190">
          <template #default="{ row }">
            <div style="font-weight: 600">{{ row.ruleName }}</div>
            <div class="muted" style="font-size: 12px">{{ row.categoryName }}</div>
          </template>
        </el-table-column>
        <el-table-column label="Points" width="120">
          <template #default="{ row }">
            <div>Req. {{ formatPoints(row.appliedPoints) }}</div>
            <div class="muted" style="font-size: 12px">Tier-1: {{ formatPoints(row.awardedPoints) }}</div>
          </template>
        </el-table-column>
        <el-table-column v-if="tier === 2" label="Tier-1 decision" width="160">
          <template #default="{ row }">
            <template v-if="row.tier1Review">
              <div>{{ actionLabel(row.tier1Review.action) }} · {{ formatPoints(row.tier1Review.pointsAfter) }} pts</div>
              <div class="muted" style="font-size: 12px">{{ row.tier1Review.reviewerName }}</div>
            </template>
            <span v-else class="muted">—</span>
          </template>
        </el-table-column>
        <el-table-column label="Status" width="120">
          <template #default="{ row }"><StatusTag :status="row.status" /></template>
        </el-table-column>
        <el-table-column label="Actions" width="240" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" @click="openDrawer(row)">View</el-button>
            <template v-if="isActionable(row)">
              <el-button link type="success" @click="openDecision(row, 'approve')">Approve</el-button>
              <el-button link type="danger" @click="openDecision(row, 'reject')">Reject</el-button>
              <el-button link type="warning" @click="openDecision(row, 'return')">Return</el-button>
            </template>
          </template>
        </el-table-column>
      </el-table>
      <div class="pagination-wrap">
        <el-pagination
          v-model:current-page="page"
          v-model:page-size="size"
          :total="total"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next"
          @current-change="loadQueue"
          @size-change="handleSizeChange"
        />
      </div>
    </div>

    <!-- Detail drawer -->
    <el-drawer v-model="drawerVisible" :title="drawerRow ? `Application #${drawerRow.id}` : 'Application'" size="620px">
      <template v-if="drawerRow">
        <div class="drawer-head">
          <div>
            <div class="drawer-title">{{ drawerRow.ruleName }}</div>
            <div class="muted">{{ drawerRow.categoryName }} · {{ drawerRow.termName }}</div>
          </div>
          <StatusTag :status="drawerRow.status" />
        </div>

        <el-descriptions :column="2" border size="small" style="margin-top: 14px">
          <el-descriptions-item label="Student">
            {{ drawerRow.studentName }} <span class="muted">({{ drawerRow.studentNo }})</span>
          </el-descriptions-item>
          <el-descriptions-item label="Class">{{ drawerRow.className }}</el-descriptions-item>
          <el-descriptions-item label="Requested points">{{ formatPoints(drawerRow.appliedPoints) }}</el-descriptions-item>
          <el-descriptions-item label="Recommended / awarded">
            {{ formatPoints(drawerRow.awardedPoints) }}
          </el-descriptions-item>
          <el-descriptions-item label="Rule range">
            {{ drawerRow.ruleMinPoints ?? '0' }}–{{ drawerRow.ruleMaxPoints ?? '∞' }} pts
          </el-descriptions-item>
          <el-descriptions-item label="Version">v{{ drawerRow.version }}</el-descriptions-item>
          <el-descriptions-item label="Submitted">{{ formatDateTime(drawerRow.submittedAt) }}</el-descriptions-item>
          <el-descriptions-item label="Last review">{{ formatDateTime(drawerRow.reviewedAt) }}</el-descriptions-item>
        </el-descriptions>

        <div v-if="tier === 2" class="tier1-box">
          <div class="tier1-title">Tier-1 decision</div>
          <template v-if="drawerRow.tier1Review">
            <div class="tier1-line">
              <b>{{ actionLabel(drawerRow.tier1Review.action) }}</b>
              <template v-if="drawerRow.tier1Review.pointsAfter !== null && drawerRow.tier1Review.pointsAfter !== undefined">
                · {{ formatPoints(drawerRow.tier1Review.pointsAfter) }} pts
              </template>
              <span class="muted"> · {{ drawerRow.tier1Review.reviewerName }} · {{ formatDateTime(drawerRow.tier1Review.createdAt) }}</span>
            </div>
            <div v-if="drawerRow.tier1Review.comment" class="tier1-comment">{{ drawerRow.tier1Review.comment }}</div>
            <div class="muted" style="font-size: 12px; margin-top: 6px">
              You may confirm the tier-1 points, adjust them within the rule range, or reject/return the application.
            </div>
          </template>
          <div v-else class="muted">No tier-1 decision recorded.</div>
        </div>

        <h4 class="drawer-subtitle">Reason</h4>
        <p class="reason-text">{{ drawerRow.reason }}</p>

        <h4 class="drawer-subtitle">Attachment</h4>
        <AttachmentPreview
          :url="drawerRow.attachmentUrl"
          :name="drawerRow.attachmentName"
          :type="drawerRow.attachmentType"
        />

        <h4 class="drawer-subtitle">Review trail</h4>
        <el-empty v-if="!drawerRow.reviewLogs?.length" description="No review decisions yet" :image-size="60" />
        <el-timeline v-else>
          <el-timeline-item
            v-for="log in drawerRow.reviewLogs"
            :key="log.id"
            :timestamp="formatDateTime(log.createdAt)"
            placement="top"
            :type="log.action === 'APPROVE' ? 'success' : log.action === 'REJECT' ? 'danger' : 'warning'"
          >
            <b>Tier {{ log.tier }} · {{ actionLabel(log.action) }}</b>
            <template v-if="log.pointsAfter !== null && log.pointsAfter !== undefined">
              · {{ formatPoints(log.pointsAfter) }} pts
            </template>
            <div class="muted" style="font-size: 12px">{{ log.reviewerName || 'Reviewer' }}</div>
            <div v-if="log.comment" class="log-comment">{{ log.comment }}</div>
          </el-timeline-item>
        </el-timeline>
      </template>
    </el-drawer>

    <!-- Single decision dialog -->
    <el-dialog v-model="decisionVisible" :title="decisionTitle" width="540px" destroy-on-close>
      <template v-if="decisionRow">
        <el-descriptions :column="2" border size="small" style="margin-bottom: 14px">
          <el-descriptions-item label="Student">{{ decisionRow.studentName }} ({{ decisionRow.studentNo }})</el-descriptions-item>
          <el-descriptions-item label="Award item">{{ decisionRow.ruleName }}</el-descriptions-item>
          <el-descriptions-item label="Requested">{{ formatPoints(decisionRow.appliedPoints) }} pts</el-descriptions-item>
          <el-descriptions-item label="Tier-1 recommendation">{{ formatPoints(decisionRow.awardedPoints) }} pts</el-descriptions-item>
        </el-descriptions>

        <el-form label-position="top">
          <el-form-item v-if="decisionMode === 'approve'" label="Points to award" required>
            <el-input-number
              v-model="decisionForm.points"
              :min="0"
              :step="0.5"
              :precision="2"
              controls-position="right"
              style="width: 100%"
            />
            <div class="muted" style="font-size: 12px; margin-top: 6px">
              Allowed range:
              {{ decisionRow.ruleMinPoints ?? '0' }}–{{ decisionRow.ruleMaxPoints ?? '∞' }} pts.
              <template v-if="tier === 1">Tier 1 forwards the recommended points to the advisor.</template>
              <template v-else>The advisor's approval freezes the final awarded points.</template>
            </div>
          </el-form-item>
          <el-form-item :label="decisionMode === 'approve' ? 'Comment' : 'Comment (required)'" required>
            <el-input
              v-model="decisionForm.comment"
              type="textarea"
              :rows="4"
              maxlength="1000"
              show-word-limit
              :placeholder="decisionCommentPlaceholder"
            />
          </el-form-item>
        </el-form>
        <el-alert
          v-if="decisionMode !== 'approve'"
          type="warning"
          :closable="false"
          show-icon
          title="The comment is required and is stored in the review log and audit log."
        />
      </template>
      <template #footer>
        <el-button @click="decisionVisible = false">Cancel</el-button>
        <el-button :type="decisionButtonType" :loading="saving" @click="submitDecision">
          {{ decisionButtonText }}
        </el-button>
      </template>
    </el-dialog>

    <!-- Batch dialog -->
    <el-dialog v-model="batchVisible" title="Batch approve" width="540px" destroy-on-close>
      <el-alert
        type="info"
        :closable="false"
        show-icon
        title="The batch is all-or-nothing. If any application is out of scope or no longer pending, the whole batch is rolled back and the failing id is returned."
        style="margin-bottom: 14px"
      />
      <div class="batch-count">{{ selectedRows.length }} application(s) selected</div>
      <el-form label-position="top">
        <el-form-item label="Points override (optional)">
          <el-input-number
            v-model="batchForm.points"
            :min="0"
            :step="0.5"
            :precision="2"
            controls-position="right"
            style="width: 100%"
          />
          <div class="muted" style="font-size: 12px; margin-top: 6px">
            Leave blank to use each application's current recommended points.
          </div>
        </el-form-item>
        <el-form-item label="Batch comment (optional)">
          <el-input v-model="batchForm.comment" type="textarea" :rows="3" maxlength="1000" show-word-limit />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="batchVisible = false">Cancel</el-button>
        <el-button type="success" :loading="saving" @click="submitBatch">Approve selected</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { useAuthStore } from '@/stores/auth'
import { listTerms } from '@/api/term'
import {
  approveApplication,
  batchApproveApplications,
  getReviewQueue,
  getReviewStats,
  rejectApplication,
  returnApplication
} from '@/api/review'
import AttachmentPreview from '@/components/AttachmentPreview.vue'
import StatusTag from '@/components/StatusTag.vue'
import { APP_STATUS_OPTIONS } from '@/utils/constants'
import {
  actionLabel,
  appStatusLabel,
  formatDateTime,
  formatPoints,
  termStatusLabel
} from '@/utils/format'

const auth = useAuthStore()

const terms = ref([])
const tier = ref(1)
const rows = ref([])
const total = ref(0)
const page = ref(1)
const size = ref(10)
const loading = ref(false)
const saving = ref(false)
const tableRef = ref()
const statusOptions = APP_STATUS_OPTIONS

const filters = reactive({ termId: null, status: '', keyword: '' })
const stats = ref({ tier1Pending: 0, tier2Pending: 0, returned: 0, approved: 0 })

const selectedRows = ref([])
const drawerVisible = ref(false)
const drawerRow = ref(null)

const decisionVisible = ref(false)
const decisionRow = ref(null)
const decisionMode = ref('approve')
const decisionForm = reactive({ points: 0, comment: '' })
const batchVisible = ref(false)
const batchForm = reactive({ points: null, comment: '' })

const currentTerm = computed(() => terms.value.find((t) => t.id === filters.termId))

function canUseTier(value) {
  if (auth.role === 'ADMIN') return true
  if (auth.role === 'REP') return value === 1
  if (auth.role === 'ADVISOR') return value === 2
  return false
}

const expectedStatus = computed(() => (tier.value === 1 ? 'PENDING_L1' : 'PENDING_L2'))

const stageBlockedMessage = computed(() => {
  const status = currentTerm.value?.status
  if (!status) return ''
  if (tier.value === 1) {
    if (['OPEN', 'REVIEW_L1'].includes(status)) return ''
    if (status === 'REVIEW_L2') return 'Tier-1 review is closed while the term is in REVIEW_L2. Move the term back to REVIEW_L1 to reopen it.'
    if (status === 'CALCULATED') return 'Results are already calculated. Reopen the term before reviewing.'
    if (status === 'PUBLISHED' || status === 'ARCHIVED') return `The term is ${status} and frozen. Reopen it before reviewing.`
    return `Tier-1 review is not available while the term is ${status}.`
  }
  if (['REVIEW_L1', 'REVIEW_L2'].includes(status)) return ''
  if (status === 'OPEN') return 'Tier-2 review opens after the administrator moves the term to REVIEW_L1.'
  if (status === 'CALCULATED') return 'Results are already calculated. Reopen the term before reviewing.'
  if (status === 'PUBLISHED' || status === 'ARCHIVED') return `The term is ${status} and frozen. Reopen it before reviewing.`
  return `Tier-2 review is not available while the term is ${status}.`
})

const canBatchApprove = computed(() => !stageBlockedMessage.value && selectedRows.value.length > 0)

function isActionable(row) {
  return row.status === expectedStatus.value && !stageBlockedMessage.value
}

function pickDefaultTerm(list) {
  return list.find((t) => ['OPEN', 'REVIEW_L1', 'REVIEW_L2'].includes(t.status)) || list[0]
}

function initialTier() {
  if (auth.role === 'ADVISOR') return 2
  if (auth.role === 'REP') return 1
  return 1
}

async function loadTerms() {
  terms.value = await listTerms()
  const preferred = pickDefaultTerm(terms.value)
  filters.termId = preferred?.id ?? null
}

async function loadQueue() {
  if (!filters.termId) return
  loading.value = true
  try {
    const result = await getReviewQueue({
      tier: tier.value,
      status: filters.status || undefined,
      keyword: filters.keyword || undefined,
      termId: filters.termId,
      page: page.value,
      size: size.value
    })
    rows.value = result.records || []
    total.value = result.total || 0
  } finally {
    loading.value = false
  }
}

async function loadStats() {
  if (!filters.termId) return
  stats.value = (await getReviewStats({ termId: filters.termId })) || stats.value
}

async function reloadAll() {
  await Promise.all([loadQueue(), loadStats()])
}

function handleTermChange() {
  page.value = 1
  selectedRows.value = []
  tableRef.value?.clearSelection()
  loadQueue()
  loadStats()
}

function handleTierChange() {
  filters.status = ''
  page.value = 1
  selectedRows.value = []
  tableRef.value?.clearSelection()
  loadQueue()
}

function handleSearch() {
  page.value = 1
  loadQueue()
}

function handleSizeChange() {
  page.value = 1
  loadQueue()
}

function handleSelectionChange(selection) {
  selectedRows.value = selection
}

function openDrawer(row) {
  drawerRow.value = row
  drawerVisible.value = true
}

function openDecision(row, mode) {
  decisionRow.value = row
  decisionMode.value = mode
  decisionForm.points =
    row.awardedPoints !== null && row.awardedPoints !== undefined
      ? Number(row.awardedPoints)
      : Number(row.appliedPoints || 0)
  decisionForm.comment = ''
  decisionVisible.value = true
}

const decisionTitle = computed(() => {
  const action = decisionMode.value === 'approve' ? 'Approve' : decisionMode.value === 'reject' ? 'Reject' : 'Return for revision'
  return `${action} · Tier ${tier.value}`
})
const decisionButtonText = computed(() => {
  if (decisionMode.value === 'approve') return tier.value === 1 ? 'Approve and forward' : 'Approve and freeze points'
  return decisionMode.value === 'reject' ? 'Reject application' : 'Return for revision'
})
const decisionButtonType = computed(() => {
  if (decisionMode.value === 'approve') return 'success'
  return decisionMode.value === 'reject' ? 'danger' : 'warning'
})
const decisionCommentPlaceholder = computed(() => {
  if (decisionMode.value === 'approve') return 'Optional comment for the review log.'
  if (decisionMode.value === 'reject') return 'Explain why this application is rejected (required).'
  return 'Explain what the student must fix before resubmitting (required).'
})

async function submitDecision() {
  if (!decisionRow.value) return
  if (!decisionForm.comment || !decisionForm.comment.trim()) {
    ElMessage.warning('A comment is required')
    return
  }
  if (decisionMode.value === 'approve' && (decisionForm.points === null || decisionForm.points === undefined)) {
    ElMessage.warning('Points are required for approval')
    return
  }
  saving.value = true
  try {
    const id = decisionRow.value.id
    const comment = decisionForm.comment.trim()
    if (decisionMode.value === 'approve') {
      await approveApplication(id, { points: decisionForm.points, comment })
      ElMessage.success(tier.value === 1 ? 'Approved and forwarded to the advisor' : 'Approved; awarded points are frozen')
    } else if (decisionMode.value === 'reject') {
      await rejectApplication(id, { comment })
      ElMessage.success('Application rejected')
    } else {
      await returnApplication(id, { comment })
      ElMessage.success('Application returned to the student')
    }
    decisionVisible.value = false
    await reloadAll()
  } catch (error) {
    // The axios interceptor shows the server message, including a 409 conflict.
  } finally {
    saving.value = false
  }
}

async function submitBatch() {
  if (selectedRows.value.length === 0) return
  saving.value = true
  try {
    const payload = {
      ids: selectedRows.value.map((row) => row.id),
      comment: batchForm.comment?.trim() || null
    }
    if (batchForm.points !== null && batchForm.points !== undefined) {
      payload.points = batchForm.points
    }
    await batchApproveApplications(payload)
    ElMessage.success(`${selectedRows.value.length} applications approved`)
    batchVisible.value = false
    batchForm.points = null
    batchForm.comment = ''
    selectedRows.value = []
    tableRef.value?.clearSelection()
    await reloadAll()
  } catch (error) {
    // The message includes the failing application id; the server rolled the batch back.
  } finally {
    saving.value = false
  }
}

onMounted(async () => {
  tier.value = initialTier()
  await loadTerms()
  await reloadAll()
})
</script>

<style scoped>
.drawer-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
}
.drawer-title {
  font-size: 18px;
  font-weight: 700;
}
.drawer-subtitle {
  margin: 20px 0 8px;
  font-size: 14px;
  font-weight: 650;
}
.reason-text {
  margin: 0;
  line-height: 1.7;
  white-space: pre-wrap;
}
.tier1-box {
  margin-top: 16px;
  border: 1px solid #d7e4ff;
  background: #f4f8ff;
  border-radius: 10px;
  padding: 12px 14px;
}
.tier1-title {
  font-weight: 700;
  color: #2457bd;
  margin-bottom: 6px;
}
.tier1-line {
  font-size: 13px;
}
.tier1-comment {
  margin-top: 6px;
  color: #4b5874;
  line-height: 1.6;
  white-space: pre-wrap;
}
.log-comment {
  margin-top: 4px;
  color: #4b5874;
  line-height: 1.6;
  white-space: pre-wrap;
}
.batch-count {
  margin-bottom: 12px;
  font-weight: 600;
}
</style>
