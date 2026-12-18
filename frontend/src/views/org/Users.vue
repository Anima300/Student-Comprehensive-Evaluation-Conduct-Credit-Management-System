<template>
  <div class="page">
    <div class="page-header">
      <div>
        <h1 class="page-title">Accounts</h1>
        <p class="page-subtitle">
          Maintain students, class representatives, advisors and administrators. Assigning a class takes effect immediately.
        </p>
      </div>
      <el-button type="primary" @click="openCreate">
        <el-icon><Plus /></el-icon>
        New account
      </el-button>
    </div>

    <div class="toolbar">
      <el-input
        v-model="filters.keyword"
        placeholder="Username, name or student number"
        clearable
        style="width: 260px"
        @keyup.enter="handleSearch"
        @clear="handleSearch"
      >
        <template #prefix><el-icon><Search /></el-icon></template>
      </el-input>
      <el-select v-model="filters.role" placeholder="All roles" clearable style="width: 180px" @change="handleSearch">
        <el-option v-for="r in roleOptions" :key="r.value" :label="r.label" :value="r.value" />
      </el-select>
      <el-select v-model="filters.status" placeholder="All statuses" clearable style="width: 150px" @change="handleSearch">
        <el-option label="Active" value="ACTIVE" />
        <el-option label="Disabled" value="DISABLED" />
      </el-select>
      <el-select v-model="filters.classId" placeholder="All classes" clearable style="width: 230px" @change="handleSearch">
        <el-option v-for="item in classes" :key="item.id" :label="item.name" :value="item.id" />
      </el-select>
      <el-button @click="handleSearch">Search</el-button>
    </div>

    <div class="table-card">
      <el-table v-loading="loading" :data="rows" size="default" empty-text="No accounts match the filters">
        <el-table-column prop="id" label="ID" width="70" />
        <el-table-column label="Username" width="140">
          <template #default="{ row }"><span class="mono">{{ row.username }}</span></template>
        </el-table-column>
        <el-table-column prop="realName" label="Name" width="140" />
        <el-table-column label="Role" width="160">
          <template #default="{ row }">
            <el-tag :type="roleType(row.role)" effect="light" round>{{ roleLabel(row.role) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="Student No." width="130">
          <template #default="{ row }">{{ row.studentNo || '—' }}</template>
        </el-table-column>
        <el-table-column label="Class / advised classes" min-width="230">
          <template #default="{ row }">
            <template v-if="row.role === 'ADVISOR'">
              {{ row.advisorClassNames?.join(', ') || '—' }}
            </template>
            <template v-else>{{ row.className || '—' }}</template>
          </template>
        </el-table-column>
        <el-table-column label="Status" width="110">
          <template #default="{ row }">
            <el-tag :type="row.status === 'ACTIVE' ? 'success' : 'info'" effect="plain" round>
              {{ row.status === 'ACTIVE' ? 'Active' : 'Disabled' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="Actions" width="150" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" @click="openEdit(row)">Edit</el-button>
            <el-button link type="danger" @click="remove(row)">Delete</el-button>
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
          @current-change="load"
          @size-change="handleSizeChange"
        />
      </div>
    </div>

    <el-dialog v-model="dialogVisible" :title="editingId ? 'Edit account' : 'New account'" width="620px" destroy-on-close>
      <el-form label-position="top">
        <el-row :gutter="14">
          <el-col :span="12">
            <el-form-item label="Username" required>
              <el-input v-model="form.username" :disabled="Boolean(editingId)" maxlength="60" placeholder="Login name" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="Real name" required>
              <el-input v-model="form.realName" maxlength="100" placeholder="Display name" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="14">
          <el-col :span="12">
            <el-form-item label="Role" required>
              <el-select v-model="form.role" style="width: 100%" @change="onRoleChange">
                <el-option v-for="r in roleOptions" :key="r.value" :label="r.label" :value="r.value" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="Status" required>
              <el-select v-model="form.status" style="width: 100%">
                <el-option label="Active" value="ACTIVE" />
                <el-option label="Disabled" value="DISABLED" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item :label="editingId ? 'New password (leave blank to keep the current one)' : 'Password (optional, defaults to 123456)'">
          <el-input v-model="form.password" type="password" show-password autocomplete="new-password" />
        </el-form-item>

        <template v-if="form.role === 'STUDENT'">
          <el-row :gutter="14">
            <el-col :span="12">
              <el-form-item label="Student number" required>
                <el-input v-model="form.studentNo" maxlength="30" placeholder="e.g. 20240101" />
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="Enrollment year">
                <el-input-number v-model="form.enrollmentYear" :min="2000" :max="2100" :step="1" style="width: 100%" />
              </el-form-item>
            </el-col>
          </el-row>
          <el-form-item label="Class" required>
            <el-select v-model="form.classId" placeholder="Select a class" style="width: 100%">
              <el-option v-for="item in classes" :key="item.id" :label="item.name" :value="item.id" />
            </el-select>
          </el-form-item>
        </template>

        <template v-else-if="form.role === 'REP'">
          <el-form-item label="Represented class" required>
            <el-select v-model="form.classId" placeholder="Select a class" style="width: 100%">
              <el-option
                v-for="item in classes"
                :key="item.id"
                :label="`${item.name}${item.repName ? ' · currently ' + item.repName : ''}`"
                :value="item.id"
              />
            </el-select>
          </el-form-item>
        </template>

        <template v-else-if="form.role === 'ADVISOR'">
          <el-form-item label="Advised classes">
            <el-select v-model="form.advisorClassIds" multiple placeholder="Select classes" style="width: 100%">
              <el-option v-for="item in classes" :key="item.id" :label="item.name" :value="item.id" />
            </el-select>
            <div class="muted" style="font-size: 12px; margin-top: 6px">
              Statistics, review queues, base scores, deductions and exports are scoped to these classes.
            </div>
          </el-form-item>
        </template>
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
import { createUser, deleteUser, listClasses, listUsers, updateUser } from '@/api/org'
import { formatDateTime, roleLabel } from '@/utils/format'

const rows = ref([])
const classes = ref([])
const total = ref(0)
const page = ref(1)
const size = ref(10)
const loading = ref(false)
const saving = ref(false)
const dialogVisible = ref(false)
const editingId = ref(null)

const filters = reactive({ keyword: '', role: '', status: '', classId: null })
const roleOptions = [
  { value: 'STUDENT', label: 'Student' },
  { value: 'REP', label: 'Class Representative' },
  { value: 'ADVISOR', label: 'Advisor' },
  { value: 'ADMIN', label: 'Administrator' }
]
const form = reactive({
  username: '',
  realName: '',
  role: 'STUDENT',
  status: 'ACTIVE',
  password: '',
  studentNo: '',
  classId: null,
  advisorClassIds: [],
  enrollmentYear: null
})

function roleType(role) {
  if (role === 'ADMIN') return 'danger'
  if (role === 'ADVISOR') return 'warning'
  if (role === 'REP') return 'success'
  return 'primary'
}

async function load() {
  loading.value = true
  try {
    const result = await listUsers({
      keyword: filters.keyword || undefined,
      role: filters.role || undefined,
      status: filters.status || undefined,
      classId: filters.classId || undefined,
      page: page.value,
      size: size.value
    })
    rows.value = result.records || []
    total.value = result.total || 0
  } finally {
    loading.value = false
  }
}

async function loadClasses() {
  classes.value = await listClasses()
}

function handleSearch() {
  page.value = 1
  load()
}

function handleSizeChange() {
  page.value = 1
  load()
}

function resetForm() {
  form.username = ''
  form.realName = ''
  form.role = 'STUDENT'
  form.status = 'ACTIVE'
  form.password = ''
  form.studentNo = ''
  form.classId = null
  form.advisorClassIds = []
  form.enrollmentYear = null
}

function openCreate() {
  editingId.value = null
  resetForm()
  dialogVisible.value = true
}

function openEdit(row) {
  editingId.value = row.id
  form.username = row.username
  form.realName = row.realName
  form.role = row.role
  form.status = row.status
  form.password = ''
  form.studentNo = row.studentNo || ''
  form.classId = row.role === 'ADVISOR' ? null : row.classId
  form.advisorClassIds = row.advisorClassIds ? [...row.advisorClassIds] : []
  form.enrollmentYear = null
  dialogVisible.value = true
}

function onRoleChange() {
  form.studentNo = ''
  form.classId = null
  form.advisorClassIds = []
  form.enrollmentYear = null
}

async function submit() {
  if (!form.username.trim() || !form.realName.trim()) {
    ElMessage.warning('Username and real name are required')
    return
  }
  if (form.role === 'STUDENT' && (!form.studentNo.trim() || !form.classId)) {
    ElMessage.warning('Student number and class are required for a student')
    return
  }
  if (form.role === 'REP' && !form.classId) {
    ElMessage.warning('A class is required for a class representative')
    return
  }
  saving.value = true
  try {
    const payload = {
      realName: form.realName.trim(),
      role: form.role,
      status: form.status
    }
    if (form.password) payload.password = form.password
    if (form.role === 'STUDENT') {
      payload.studentNo = form.studentNo.trim()
      payload.classId = form.classId
      payload.enrollmentYear = form.enrollmentYear
    } else if (form.role === 'REP') {
      payload.classId = form.classId
    } else if (form.role === 'ADVISOR') {
      payload.advisorClassIds = form.advisorClassIds
    }
    if (editingId.value) {
      await updateUser(editingId.value, payload)
      ElMessage.success('Account updated')
    } else {
      await createUser({ ...payload, username: form.username.trim() })
      ElMessage.success('Account created')
    }
    dialogVisible.value = false
    await Promise.all([load(), loadClasses()])
  } catch (error) {
    // Interceptor displays the server message.
  } finally {
    saving.value = false
  }
}

async function remove(row) {
  try {
    await ElMessageBox.confirm(
      `Delete account "${row.username}" (${roleLabel(row.role)})?`,
      'Delete account',
      { type: 'warning', confirmButtonText: 'Delete', cancelButtonText: 'Cancel' }
    )
  } catch (error) {
    return
  }
  try {
    await deleteUser(row.id)
    ElMessage.success('Account deleted')
    await Promise.all([load(), loadClasses()])
  } catch (error) {
    // Interceptor displays the server message.
  }
}

onMounted(async () => {
  await loadClasses()
  await load()
})
</script>
