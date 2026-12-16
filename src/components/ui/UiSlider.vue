<script setup lang="ts">
defineProps<{
  modelValue: number
  min: number
  max: number
  step?: number
  label?: string
  valueDisplay?: string
  disabled?: boolean
}>()

const emit = defineEmits<{
  'update:modelValue': [value: number]
}>()

function onInput(e: Event) {
  const val = parseFloat((e.target as HTMLInputElement).value)
  if (!Number.isNaN(val)) emit('update:modelValue', val)
}
</script>

<template>
  <div class="space-y-1.5">
    <div v-if="label || valueDisplay" class="flex items-center justify-between text-xs">
      <span class="font-medium text-zinc-300">{{ label }}</span>
      <span class="font-mono text-zinc-200 tabular-nums">{{ valueDisplay ?? modelValue }}</span>
    </div>
    <input
      type="range"
      class="w-full"
      :min="min"
      :max="max"
      :step="step ?? 0.01"
      :value="modelValue"
      :disabled="disabled"
      @input="onInput"
    />
  </div>
</template>
