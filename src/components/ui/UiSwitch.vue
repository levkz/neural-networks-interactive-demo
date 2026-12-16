<script setup lang="ts">
import { cn } from '@/lib/utils'

defineProps<{
  modelValue: boolean
  label?: string
}>()

const emit = defineEmits<{
  'update:modelValue': [value: boolean]
}>()
</script>

<template>
  <button
    type="button"
    role="switch"
    :aria-checked="modelValue"
    class="inline-flex items-center gap-2.5 cursor-pointer select-none"
    @click="emit('update:modelValue', !modelValue)"
  >
    <span
      :class="
        cn(
          'relative inline-flex h-5 w-9 shrink-0 items-center rounded-full border transition-colors',
          modelValue ? 'bg-emerald-500 border-emerald-400' : 'bg-zinc-800 border-zinc-700'
        )
      "
    >
      <span
        :class="
          cn(
            'inline-block h-3.5 w-3.5 rounded-full bg-white shadow transition-transform',
            modelValue ? 'translate-x-4.5' : 'translate-x-0.5'
          )
        "
      />
    </span>
    <span v-if="label" class="text-xs font-medium text-zinc-300">{{ label }}</span>
  </button>
</template>
