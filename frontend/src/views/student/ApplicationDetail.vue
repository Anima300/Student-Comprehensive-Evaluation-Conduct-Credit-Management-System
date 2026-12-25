<template>
  <div class="page">
    <div class="page-header">
      <div>
        <el-button link type="primary" @click="goBack">
          <el-icon><ArrowLeft /></el-icon>
          Back
        </el-button>
        <h1 class="page-title" style="margin-top: 8px">Application #{{ route.params.id }}</h1>
        <p class="page-subtitle">Application details, evidence and the immutable two-tier review trail.</p>
      </div>
      <el-button v-if="application && application.status.startsWith('RETURNED')" type="warning" @click="router.push('/student/applications')">
        Edit and resubmit
      </el-button>
    </div>

    <div v-loading="loading">
      <template v-if="application">
        <div class="panel">
          <div class="detail-head">
            <div>
              <div class="detail-title">{{ application.ruleName }}</div>
              <div class="muted">{{ application.categoryName }} · {{ application.termName }}</div>
            </div>
            <el-tag :type="termStatusType(application.termStatus)" effect="plain" round>
              Term: {{ termStatusLabel(application.termStatus) }}
            </el-tag>
          </div>

          <el-descriptions :column="2" border style="margin-top: 16px">
            <el-descriptions-item label="Student">
              {{ application.studentName }} <span class="muted">({{ application.studentNo }})</span>
            </el-descriptions-item>
            <el-descriptions-item label="Class">{{ application.className }}</el-descriptions-item>
            <el-descriptions-item label="Requested points">{{ formatPoints(application.appliedPoints) }}</el-descriptions-item>
            <el-descriptions-item label="Recommended / awarded points">
              {{ formatPoints(application.awardedPoints) }}
            </el-descriptions-item>
            <el-descriptions-item label="Reviewer range">
              {{ application.ruleMinPoints ?? '0' }}–{{ application.ruleMaxPoints ?? '∞' }} pts
            </el-descriptions-item>
            <el-descriptions-item label="Status"><StatusTag :status="application.status" /></el-descriptions-item>
            <el-descriptions-item label="Submitted">{{ formatDateTime(application.submittedAt) }}</el-descriptions-item>
            <el-descriptions-item label="Last review">{{ formatDateTime(application.reviewedAt) }}</el-descriptions-item>
            <el-descriptions-item label="Optimistic-lock version">v{{ application.version }}</el-descriptions-item>
            <el-descriptions-item label="Current tier">{{ application.currentTier }}</el-descriptions-item>
          </el-descriptions>

          <h3 class="sub-title">Reason and evidence</h3>
          <p class="reason-text">{{ application.reason }}</p>
          <AttachmentPreview
            :url="application.attachmentUrl"
            :name="application.attachmentName"
            :type="application.attachmentType"
          />
        </div>

        <div class="panel">
          <h2 class="panel-title">Immutable review trail</h2>
          <div class="midterm-highlight midterm-highlight--history">
            <span class="midterm-pill midterm-pill--history">CR-6B</span>
            <span>
              <strong>Complete two-tier audit trail</strong> — every Class Representative and Advisor decision keeps its
              reviewer, action, points, comment and timestamp. Earlier decisions are never overwritten.
            </span>
          </div>
          <el-empty v-if="!application.reviewLogs?.length" description="No review decisions yet" :image-size="70" />
          <el-timeline v-else class="timeline-panel">
            <el-timeline-item
              v-for="log in application.reviewLogs"
              :key="log.id"
              :timestamp="formatDateTime(log.createdAt)"
              placement="top"
              :type="log.action === 'APPROVE' ? 'success' : log.action === 'REJECT' ? 'danger' : 'warning'"
            >
              <div class="log-card" :class="log.tier === 1 ? 'tier-one' : 'tier-two'">
                <div class="log-head">
                  <span class="log-title">
                    <el-tag
                      :type="log.tier === 1 ? 'primary' : 'success'"
                      effect="plain"
                      size="small"
                      round
                    >
                      Tier {{ log.tier }} · {{ log.tier === 1 ? 'Class Rep' : 'Advisor' }}
                    </el-tag>
                    <span class="log-action">· {{ actionLabel(log.action) }}</span>
                    <template v-if="log.pointsAfter !== null && log.pointsAfter !== undefined">
                      · {{ formatPoints(log.pointsAfter) }} pts
                    </template>
                  </span>
                  <span class="muted">{{ log.reviewerName || 'Reviewer' }}</span>
                </div>
                <div v-if="log.comment" class="log-comment">{{ log.comment }}</div>
              </div>
            </el-timeline-item>
          </el-timeline>
        </div>
      </template>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getApplication } from '@/api/application'
import AttachmentPreview from '@/components/AttachmentPreview.vue'
import StatusTag from '@/components/StatusTag.vue'
import { actionLabel, formatDateTime, formatPoints, termStatusLabel, termStatusType } from '@/utils/format'

const route = useRoute()
const router = useRouter()
const loading = ref(false)
const application = ref(null)
const backTarget = computed(() => (router.options.history.state.back ? null : '/dashboard'))

async function load() {
  loading.value = true
  try {
    application.value = await getApplication(route.params.id)
  } finally {
    loading.value = false
  }
}

function goBack() {
  if (backTarget.value) {
    router.push(backTarget.value)
  } else {
    router.back()
  }
}

onMounted(load)
</script>

<style scoped>
.detail-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
}
.detail-title {
  font-size: 19px;
  font-weight: 700;
}
.sub-title {
  margin: 22px 0 8px;
  font-size: 14px;
  font-weight: 650;
}
.reason-text {
  margin: 0 0 14px;
  line-height: 1.7;
  white-space: pre-wrap;
}
.log-card {
  border: 1px solid var(--app-border);
  border-radius: 8px;
  padding: 10px 12px;
  background: #fff;
}
.log-card.tier-one {
  border-left: 4px solid #2f6fed;
  background: #f5f8ff;
}
.log-card.tier-two {
  border-left: 4px solid #16a34a;
  background: #f3fbf6;
}
.log-head {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  font-size: 13px;
}
.log-title {
  display: inline-flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 4px;
}
.log-action {
  font-weight: 650;
}
.log-comment {
  margin-top: 6px;
  color: #4b5874;
  line-height: 1.6;
  white-space: pre-wrap;
}
</style>
