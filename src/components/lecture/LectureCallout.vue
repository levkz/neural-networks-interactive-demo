<script setup lang="ts">
import { computed } from 'vue'
import { AlertTriangle, FlaskConical, Lightbulb, Sigma } from 'lucide-vue-next'
import { cn } from '@/lib/utils'

const props = withDefaults(
  defineProps<{
    variant?: 'intuition' | 'math' | 'try' | 'warning'
    title?: string
    class?: string
  }>(),
  {
    variant: 'intuition',
  }
)

const meta = computed(() => {
  switch (props.variant) {
    case 'math':
      return {
        icon: Sigma,
        defaultTitle: 'Математична ідея',
        box: 'border-sky-500/35 bg-sky-500/5',
        header: 'text-sky-300',
      }
    case 'try':
      return {
        icon: FlaskConical,
        defaultTitle: 'Спробуй самостійно в лабораторії нижче',
        box: 'border-emerald-500/40 bg-emerald-500/5',
        header: 'text-emerald-300',
      }
    case 'warning':
      return {
        icon: AlertTriangle,
        defaultTitle: 'Важлива деталь / пастка',
        box: 'border-amber-500/40 bg-amber-500/5',
        header: 'text-amber-300',
      }
    default:
      return {
        icon: Lightbulb,
        defaultTitle: 'Інтуїція',
        box: 'border-violet-500/35 bg-violet-500/5',
        header: 'text-violet-300',
      }
  }
})
</script>

<template>
  <div :class="cn('rounded-xl border p-4 space-y-2 text-sm', meta.box, $props.class)">
    <div :class="cn('flex items-center gap-2 font-semibold', meta.header)">
      <component :is="meta.icon" class="h-4 w-4 shrink-0" />
      <span>{{ title ?? meta.defaultTitle }}</span>
    </div>
    <div class="text-zinc-300 leading-relaxed text-[13.5px] space-y-1.5">
      <slot />
    </div>
  </div>
</template>
