<template>
  <el-tag :type="appStatusType(status)" effect="light" round>{{ appStatusLabel(status) }}</el-tag>
</template>

<script setup>
import { appStatusLabel, appStatusType } from '@/utils/format'

defineProps({
  status: { type: String, default: '' }
})
</script>
