<script setup lang="ts">
import { ref } from 'vue'
import { CheckCircle2, HelpCircle, XCircle } from 'lucide-vue-next'
import UiCard from '@/components/ui/UiCard.vue'

const props = defineProps<{
  question: string
  options: string[]
  correctIndex: number
  explanation: string
}>()

const emit = defineEmits<{
  answered: [correct: boolean]
}>()

const selectedIndex = ref<number | null>(null)

function choose(idx: number) {
  if (selectedIndex.value !== null) return
  selectedIndex.value = idx
  emit('answered', idx === props.correctIndex)
}
</script>

<template>
  <UiCard class="p-5 border-zinc-800 bg-zinc-950/80 space-y-3.5">
    <div class="flex items-start gap-2.5">
      <HelpCircle class="h-5 w-5 text-emerald-400 shrink-0 mt-0.5" />
      <div class="space-y-1">
        <div class="text-[11px] font-semibold uppercase tracking-wider text-emerald-400">
          Перевір себе
        </div>
        <h4 class="text-sm sm:text-base font-semibold text-zinc-100">
          {{ question }}
        </h4>
      </div>
    </div>

    <div class="grid grid-cols-1 gap-2 sm:grid-cols-2">
      <button
        v-for="(opt, idx) in options"
        :key="idx"
        type="button"
        :disabled="selectedIndex !== null"
        class="flex items-center justify-between gap-2 rounded-lg border px-3.5 py-2.5 text-left text-xs sm:text-sm transition-colors cursor-pointer disabled:cursor-default"
        :class="
          selectedIndex === null
            ? 'border-zinc-800 bg-zinc-900/70 text-zinc-200 hover:border-zinc-600 hover:bg-zinc-800/80'
            : idx === correctIndex
              ? 'border-emerald-500/70 bg-emerald-500/15 text-emerald-200 font-medium'
              : idx === selectedIndex
                ? 'border-red-500/70 bg-red-500/15 text-red-200'
                : 'border-zinc-800/60 bg-zinc-900/30 text-zinc-500'
        "
        @click="choose(idx)"
      >
        <span>{{ opt }}</span>
        <CheckCircle2 v-if="selectedIndex !== null && idx === correctIndex" class="h-4 w-4 text-emerald-400 shrink-0" />
        <XCircle v-else-if="selectedIndex === idx && idx !== correctIndex" class="h-4 w-4 text-red-400 shrink-0" />
      </button>
    </div>

    <div
      v-if="selectedIndex !== null"
      class="rounded-lg border p-3 text-xs sm:text-[13px] leading-relaxed"
      :class="
        selectedIndex === correctIndex
          ? 'border-emerald-500/40 bg-emerald-500/10 text-emerald-200'
          : 'border-amber-500/40 bg-amber-500/10 text-zinc-200'
      "
    >
      <strong class="block mb-0.5">
        {{ selectedIndex === correctIndex ? 'Правильно!' : 'Майже — ось пояснення:' }}
      </strong>
      {{ explanation }}
    </div>
  </UiCard>
</template>
