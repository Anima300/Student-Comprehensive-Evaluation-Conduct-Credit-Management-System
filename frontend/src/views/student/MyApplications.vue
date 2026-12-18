<template>
  <div class="page">
    <div class="page-header">
      <div>
        <h1 class="page-title">My Applications</h1>
        <p class="page-subtitle">Submit bonus-point applications with evidence and follow the two-tier review.</p>
      </div>
      <el-tooltip
        :disabled="canCreate"
        content="New applications are accepted only while the selected term is OPEN."
        placement="bottom"
      >
        <span>
          <el-button type="primary" :disabled="!canCreate" @click="openCreate">
            <el-icon><Plus /></el-icon>
            New application
          </el-button>
        </span>
      </el-tooltip>
    </div>

    <div class="toolbar">
      <el-select v-model="filters.termId" placeholder="Term" style="width: 230px" @change="handleSearch">
        <el-option
          v-for="term in terms"
          :key="term.id"
          :label="`${term.name} · ${termStatusLabel(term.status)}`"
          :value="term.id"
        />
      </el-select>
      <el-select v-model="filters.status" placeholder="All statuses" clearable style="width: 170px" @change="handleSearch">
        <el-option v-for="item in statusOptions" :key="item.value" :label="item.label" :value="item.value" />
      </el-select>
      <el-input
        v-model="filters.keyword"
        placeholder="Search award item or reason"
        clearable
        style="width: 260px"
        @keyup.enter="handleSearch"
        @clear="handleSearch"
      >
        <template #prefix><el-icon><Search /></el-icon></template>
      </el-input>
      <el-button @click="handleSearch">Search</el-button>
      <div class="toolbar-spacer"></div>
      <span v-if="selectedTerm" class="muted">
        Term status:
        <el-tag :type="termStatusType(selectedTerm.status)" effect="light" size="small" round>
          {{ termStatusLabel(selectedTerm.status) }}
        </el-tag>
      </span>
    </div>

    <div class="table-card">
      <el-table v-loading="loading" :data="rows" size="default" empty-text="No applications match the filters">
        <el-table-column label="Award item" min-width="220">
          <template #default="{ row }">
            <div style="font-weight: 600">{{ row.ruleName }}</div>
            <div class="muted" style="font-size: 12px">{{ row.categoryName }} · {{ row.termName }}</div>
          </template>
        </el-table-column>
        <el-table-column label="Requested" width="100">
          <template #default="{ row }">{{ formatPoints(row.appliedPoints) }}</template>
        </el-table-column>
        <el-table-column label="Awarded" width="100">
          <template #default="{ row }">{{ formatPoints(row.awardedPoints) }}</template>
        </el-table-column>
        <el-table-column label="Status" width="135">
          <template #default="{ row }"><StatusTag :status="row.status" /></template>
        </el-table-column>
        <el-table-column label="Submitted" width="160">
          <template #default="{ row }">{{ formatDateTime(row.submittedAt) }}</template>
        </el-table-column>
        <el-table-column label="Reason" min-width="200" show-overflow-tooltip>
          <template #default="{ row }">{{ row.reason }}</template>
        </el-table-column>
        <el-table-column label="Actions" width="170" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" @click="router.push(`/student/applications/${row.id}`)">View</el-button>
            <el-button
              v-if="row.status.startsWith('RETURNED')"
              link
              type="warning"
              @click="openResubmit(row)"
            >
              Resubmit
            </el-button>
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
          @current-change="loadApplications"
          @size-change="handleSizeChange"
        />
      </div>
    </div>

    <el-dialog
      v-model="dialogVisible"
      :title="dialogMode === 'create' ? 'New bonus application' : 'Resubmit returned application'"
      width="620px"
      destroy-on-close
    >
      <el-form label-position="top">
        <el-form-item label="Term">
          <el-input :model-value="dialogTermName" disabled />
        </el-form-item>

        <template v-if="dialogMode === 'create'">
          <el-form-item label="Bonus category">
            <el-select v-model="form.categoryId" placeholder="Select a category" style="width: 100%" @change="onCategoryChange">
              <el-option
                v-for="category in bonusCategories"
                :key="category.id"
                :label="category.name"
                :value="category.id"
              />
            </el-select>
          </el-form-item>
          <el-form-item label="Award item">
            <el-select
              v-model="form.ruleId"
              placeholder="Select an award item"
              style="width: 100%"
              :disabled="!form.categoryId"
            >
              <el-option
                v-for="rule in availableRules"
                :key="rule.id"
                :label="`${rule.name} · ${formatPoints(rule.points)} pts`"
                :value="rule.id"
              />
            </el-select>
            <div v-if="selectedRule" class="muted" style="font-size: 12px; margin-top: 6px">
              Default points: {{ formatPoints(selectedRule.points) }}
              <template v-if="selectedRule.minPoints !== null || selectedRule.maxPoints !== null">
                · reviewer range:
                {{ selectedRule.minPoints ?? '0' }}–{{ selectedRule.maxPoints ?? '∞' }} pts
              </template>
            </div>
          </el-form-item>
        </template>

        <el-form-item v-else label="Award item">
          <el-input :model-value="`${editingRow?.ruleName} (${formatPoints(editingRow?.appliedPoints)} pts)`" disabled />
        </el-form-item>

        <el-form-item label="Reason / evidence summary" required>
          <el-input
            v-model="form.reason"
            type="textarea"
            :rows="4"
            maxlength="1000"
            show-word-limit
            placeholder="Explain the activity, date and what the evidence shows."
          />
        </el-form-item>

        <el-form-item label="Supporting attachment (image or PDF, max 10 MB)">
          <div class="full-width">
            <el-upload
              v-if="!attachment"
              :show-file-list="false"
              accept=".jpg,.jpeg,.png,.gif,.webp,.pdf"
              :http-request="handleUpload"
            >
              <el-button :loading="uploading">
                <el-icon><Upload /></el-icon>
                Upload evidence
              </el-button>
            </el-upload>
            <div v-if="attachment" class="attachment-box">
              <AttachmentPreview :url="attachment.url" :name="attachment.name" :type="attachment.type" />
              <div style="margin-top: 8px">
                <el-button size="small" @click="attachment = null">Remove attachment</el-button>
              </div>
            </div>
          </div>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">Cancel</el-button>
        <el-button type="primary" :loading="saving" @click="submitForm">
          {{ dialogMode === 'create' ? 'Submit application' : 'Resubmit application' }}
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { listTerms } from '@/api/term'
import { listCategories } from '@/api/category'
import { listRules } from '@/api/rule'
import { createApplication, listMyApplications, resubmitApplication } from '@/api/application'
import { uploadFile } from '@/api/file'
import AttachmentPreview from '@/components/AttachmentPreview.vue'
import StatusTag from '@/components/StatusTag.vue'
import { APP_STATUS_OPTIONS } from '@/utils/constants'
import {
  formatDateTime,
  formatPoints,
  termStatusLabel,
  termStatusType
} from '@/utils/format'

const router = useRouter()

const terms = ref([])
const categories = ref([])
const rules = ref([])
const rows = ref([])
const total = ref(0)
const page = ref(1)
const size = ref(10)
const loading = ref(false)
const saving = ref(false)
const uploading = ref(false)

const filters = reactive({ termId: null, status: '', keyword: '' })
const statusOptions = APP_STATUS_OPTIONS

const dialogVisible = ref(false)
const dialogMode = ref('create')
const editingRow = ref(null)
const attachment = ref(null)
const form = reactive({ categoryId: null, ruleId: null, reason: '' })

const selectedTerm = computed(() => terms.value.find((t) => t.id === filters.termId))
const canCreate = computed(() => selectedTerm.value?.status === 'OPEN')
const bonusCategories = computed(() => categories.value.filter((c) => c.status === 'ACTIVE'))
const availableRules = computed(() =>
  rules.value.filter((r) => r.categoryId === form.categoryId && r.status === 'ACTIVE')
)
const selectedRule = computed(() => rules.value.find((r) => r.id === form.ruleId))
const dialogTermName = computed(() => {
  if (dialogMode.value === 'resubmit') return editingRow.value?.termName || selectedTerm.value?.name || ''
  return selectedTerm.value?.name || ''
})

function pickDefaultTerm(list) {
  return list.find((t) => ['OPEN', 'REVIEW_L1', 'REVIEW_L2'].includes(t.status)) || list[0]
}

async function loadTermsAndOptions() {
  const [termList, categoryList, ruleList] = await Promise.all([
    listTerms(),
    listCategories({ type: 'BONUS' }),
    listRules({ type: 'BONUS', status: 'ACTIVE' })
  ])
  terms.value = termList
  categories.value = categoryList
  rules.value = ruleList
  const preferred = pickDefaultTerm(termList)
  filters.termId = preferred?.id ?? null
}

async function loadApplications() {
  if (!filters.termId) {
    rows.value = []
    total.value = 0
    return
  }
  loading.value = true
  try {
    const result = await listMyApplications({
      termId: filters.termId,
      status: filters.status || undefined,
      keyword: filters.keyword || undefined,
      page: page.value,
      size: size.value
    })
    rows.value = result.records || []
    total.value = result.total || 0
  } finally {
    loading.value = false
  }
}

function handleSearch() {
  page.value = 1
  loadApplications()
}

function handleSizeChange() {
  page.value = 1
  loadApplications()
}

function resetForm() {
  form.categoryId = null
  form.ruleId = null
  form.reason = ''
  attachment.value = null
  editingRow.value = null
}

function openCreate() {
  resetForm()
  dialogMode.value = 'create'
  dialogVisible.value = true
}

function openResubmit(row) {
  resetForm()
  dialogMode.value = 'resubmit'
  editingRow.value = row
  form.reason = row.reason || ''
  attachment.value = row.attachmentUrl
    ? { url: row.attachmentUrl, name: row.attachmentName, size: row.attachmentSize, type: row.attachmentType }
    : null
  dialogVisible.value = true
}

function onCategoryChange() {
  form.ruleId = null
}

async function handleUpload(options) {
  uploading.value = true
  try {
    const info = await uploadFile(options.file)
    attachment.value = info
    options.onSuccess?.(info)
    ElMessage.success('Evidence uploaded')
  } catch (error) {
    options.onError?.(error)
  } finally {
    uploading.value = false
  }
}

function attachmentPayload() {
  return {
    attachmentUrl: attachment.value?.url || null,
    attachmentName: attachment.value?.name || null,
    attachmentSize: attachment.value?.size || null,
    attachmentType: attachment.value?.type || null
  }
}

async function submitForm() {
  if (!form.reason || !form.reason.trim()) {
    ElMessage.warning('Reason / evidence summary is required')
    return
  }
  if (dialogMode.value === 'create') {
    if (!selectedTerm.value || selectedTerm.value.status !== 'OPEN') {
      ElMessage.warning('Applications are only accepted while the term is OPEN')
      return
    }
    if (!form.categoryId || !form.ruleId) {
      ElMessage.warning('Select a bonus category and an award item')
      return
    }
  }
  saving.value = true
  try {
    if (dialogMode.value === 'create') {
      await createApplication({
        termId: filters.termId,
        ruleId: form.ruleId,
        reason: form.reason.trim(),
        ...attachmentPayload()
      })
      ElMessage.success('Application submitted for tier-1 review')
    } else {
      await resubmitApplication(editingRow.value.id, {
        reason: form.reason.trim(),
        ...attachmentPayload()
      })
      ElMessage.success('Application resubmitted; version incremented')
    }
    dialogVisible.value = false
    await loadApplications()
  } catch (error) {
    // The axios interceptor displays the server message.
  } finally {
    saving.value = false
  }
}

onMounted(async () => {
  await loadTermsAndOptions()
  await loadApplications()
})
</script>
