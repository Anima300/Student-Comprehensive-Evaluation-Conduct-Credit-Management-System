<template>
  <div>
    <div v-if="!url" class="muted">No attachment</div>
    <div v-else class="attachment-box">
      <template v-if="isImage">
        <el-image
          :src="url"
          :preview-src-list="[url]"
          :alt="name || 'Attachment'"
          fit="contain"
          style="max-width: 100%; max-height: 360px"
        />
        <div class="attachment-name">
          <a :href="url" target="_blank" rel="noopener">{{ name || url }}</a>
        </div>
      </template>
      <template v-else-if="isPdf">
        <div class="attachment-name">
          <el-link type="primary" :href="url" target="_blank" rel="noopener">
            {{ name || 'Open PDF' }}
          </el-link>
          <span class="muted"> · opens in a new tab</span>
        </div>
      </template>
      <template v-else>
        <el-link type="primary" :href="url" target="_blank" rel="noopener">
          {{ name || url }}
        </el-link>
      </template>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { isImageAttachment, isPdfAttachment } from '@/utils/format'

const props = defineProps({
  url: { type: String, default: '' },
  name: { type: String, default: '' },
  type: { type: String, default: '' }
})

const isImage = computed(() => isImageAttachment(props.type, props.name))
const isPdf = computed(() => isPdfAttachment(props.type, props.name))
</script>

<style scoped>
.attachment-name {
  margin-top: 8px;
  font-size: 13px;
  word-break: break-all;
}
</style>
