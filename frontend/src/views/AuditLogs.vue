<template>
  <div class="page">
    <div class="page-header">
      <div>
        <h1 class="page-title">Audit Logs</h1>
        <p class="page-subtitle">Every state change and every rejected attempt (for example reviewing a published term) is recorded.</p>
      </div>
    </div>

    <div class="toolbar">
      <el-input v-model="filters.module" placeholder="Module, e.g. review" clearable style="width: 190px" @keyup.enter="handleSearch" />
      <el-input v-model="filters.action" placeholder="Action, e.g. APPROVE" clearable style="width: 190px" @keyup.enter="handleSearch" />
      <el-button @click="handleSearch">Search</el-button>
      <el-button @click="resetFilters">Reset</el-button>
    </div>

    <div class="table-card">
      <el-table v-loading="loading" :data="rows" size="default" empty-text="No audit entries">
        <el-table-column prop="id" label="ID" width="75" />
        <el-table-column prop="userId" label="User" width="80" />
        <el-table-column prop="module" label="Module" width="120" />
        <el-table-column prop="action" label="Action" width="170" />
        <el-table-column prop="targetId" label="Target" width="90" />
        <el-table-column label="Created" width="170">
          <template #default="{ row }">{{ formatDateTime(row.createdAt) }}</template>
        </el-table-column>
        <el-table-column label="After" min-width="280" show-overflow-tooltip>
          <template #default="{ row }">{{ row.afterJson || '—' }}</template>
        </el-table-column>
        <el-table-column label="Actions" width="90" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" @click="openDetail(row)">View</el-button>
          </template>
        </el-table-column>
      </el-table>
      <div class="pagination-wrap">
        <el-pagination
          v-model:current-page="page"
          v-model:page-size="size"
          :total="total"
          :page-sizes="[20, 50, 100]"
          layout="total, sizes, prev, pager, next"
          @current-change="load"
          @size-change="handleSizeChange"
        />
      </div>
    </div>

    <el-dialog v-model="detailVisible" title="Audit entry" width="720px">
      <template v-if="detailRow">
        <el-descriptions :column="2" border size="small" style="margin-bottom: 14px">
          <el-descriptions-item label="ID">{{ detailRow.id }}</el-descriptions-item>
          <el-descriptions-item label="User">{{ detailRow.userId ?? '—' }}</el-descriptions-item>
          <el-descriptions-item label="Module">{{ detailRow.module }}</el-descriptions-item>
          <el-descriptions-item label="Action">{{ detailRow.action }}</el-descriptions-item>
          <el-descriptions-item label="Target">{{ detailRow.targetId ?? '—' }}</el-descriptions-item>
          <el-descriptions-item label="Created">{{ formatDateTime(detailRow.createdAt) }}</el-descriptions-item>
        </el-descriptions>
        <div class="json-label">Before</div>
        <pre class="json-block">{{ pretty(detailRow.beforeJson) }}</pre>
        <div class="json-label">After</div>
        <pre class="json-block">{{ pretty(detailRow.afterJson) }}</pre>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { listAuditLogs } from '@/api/audit'
import { formatDateTime } from '@/utils/format'

const rows = ref([])
const total = ref(0)
const page = ref(1)
const size = ref(20)
const loading = ref(false)
const filters = reactive({ module: '', action: '' })
const detailVisible = ref(false)
const detailRow = ref(null)

function pretty(value) {
  if (!value) return '—'
  try {
    return JSON.stringify(JSON.parse(value), null, 2)
  } catch (error) {
    return value
  }
}

async function load() {
  loading.value = true
  try {
    const result = await listAuditLogs({
      page: page.value,
      size: size.value,
      module: filters.module || undefined,
      action: filters.action || undefined
    })
    rows.value = result.records || []
    total.value = result.total || 0
  } finally {
    loading.value = false
  }
}

function handleSearch() {
  page.value = 1
  load()
}

function resetFilters() {
  filters.module = ''
  filters.action = ''
  page.value = 1
  load()
}

function handleSizeChange() {
  page.value = 1
  load()
}

function openDetail(row) {
  detailRow.value = row
  detailVisible.value = true
}

onMounted(load)
</script>

<style scoped>
.json-label {
  font-weight: 650;
  margin: 12px 0 6px;
  font-size: 13px;
}
.json-block {
  margin: 0;
  padding: 12px;
  background: #f6f8fc;
  border: 1px solid var(--app-border);
  border-radius: 8px;
  max-height: 220px;
  overflow: auto;
  font-size: 12px;
  line-height: 1.6;
  white-space: pre-wrap;
  word-break: break-word;
}
</style>
