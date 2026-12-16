<script setup lang="ts">
import { cn } from '@/lib/utils'

defineProps<{
  class?: string
}>()
</script>

<template>
  <div :class="cn('rounded-xl border border-zinc-800 bg-[#111318] text-zinc-100 shadow-lg', $props.class)">
    <slot />
  </div>
</template>
