<script setup lang="ts">
import { cn } from '@/lib/utils'

defineProps<{
  variant?: 'default' | 'secondary' | 'outline' | 'success' | 'danger'
  class?: string
}>()
</script>

<template>
  <span
    :class="
      cn(
        'inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-medium transition-colors',
        variant === 'success' && 'border-emerald-500/40 bg-emerald-500/15 text-emerald-300',
        variant === 'danger' && 'border-red-500/40 bg-red-500/15 text-red-300',
        variant === 'secondary' && 'border-zinc-700 bg-zinc-800 text-zinc-300',
        (!variant || variant === 'default') && 'border-zinc-700 bg-zinc-900 text-zinc-200',
        variant === 'outline' && 'border-zinc-700 bg-transparent text-zinc-300',
        $props.class
      )
    "
  >
    <slot />
  </span>
</template>
