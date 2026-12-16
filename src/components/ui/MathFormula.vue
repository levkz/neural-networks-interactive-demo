<script setup lang="ts">
import { computed } from 'vue'
import katex from 'katex'

const props = defineProps<{
  tex: string
  displayMode?: boolean
  class?: string
}>()

const html = computed(() =>
  katex.renderToString(props.tex, {
    displayMode: props.displayMode ?? false,
    throwOnError: false,
    strict: false,
  })
)
</script>

<template>
  <span :class="$props.class" v-html="html" />
</template>
