<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'
import {
  BookOpen,
  CheckCircle2,
  ChevronLeft,
  ChevronRight,
  Clock,
  ExternalLink,
  PanelLeftClose,
  PanelLeftOpen,
  Trophy,
} from 'lucide-vue-next'
import Chapter0Intro from '@/components/lecture/chapters/Chapter0Intro.vue'
import Chapter1Neuron from '@/components/lecture/chapters/Chapter1Neuron.vue'
import Chapter2Activation from '@/components/lecture/chapters/Chapter2Activation.vue'
import Chapter3Nonlinearity from '@/components/lecture/chapters/Chapter3Nonlinearity.vue'
import Chapter4LossLr from '@/components/lecture/chapters/Chapter4LossLr.vue'
import Chapter5Gradient from '@/components/lecture/chapters/Chapter5Gradient.vue'
import Chapter6Backprop from '@/components/lecture/chapters/Chapter6Backprop.vue'
import Chapter7Mnist from '@/components/lecture/chapters/Chapter7Mnist.vue'
import Chapter8Summary from '@/components/lecture/chapters/Chapter8Summary.vue'
import UiButton from '@/components/ui/UiButton.vue'
import UiBadge from '@/components/ui/UiBadge.vue'

interface ChapterDef {
  id: number
  short: string
  title: string
  minutes: number
  component: unknown
}

const chapters: ChapterDef[] = [
  { id: 0, short: '0. Вступ', title: 'Привітання, посилання та відео 3Blue1Brown', minutes: 2, component: Chapter0Intro },
  { id: 1, short: '1. Нейрони та шари', title: 'Що таке нейрон і навіщо потрібні нейромережі?', minutes: 3, component: Chapter1Neuron },
  { id: 2, short: '2. Сигмоїда σ(z)', title: 'Нелінійність та Сигмоїда', minutes: 4, component: Chapter2Activation },
  { id: 3, short: '3. Множення чисел', title: 'Сила нелінійності: множення двох чисел', minutes: 4, component: Chapter3Nonlinearity },
  { id: 4, short: '4. Loss та η', title: 'Функція втрат і Learning Rate', minutes: 3, component: Chapter4LossLr },
  { id: 5, short: '5. Градієнтний спуск', title: 'Градієнтний спуск та екстремуми', minutes: 4, component: Chapter5Gradient },
  { id: 6, short: '6. Backpropagation', title: 'Backpropagation і Chain Rule', minutes: 4, component: Chapter6Backprop },
  { id: 7, short: '7. Цифри (MNIST)', title: 'Розпізнавання рукописних цифр', minutes: 5, component: Chapter7Mnist },
  { id: 8, short: '8. Підсумок і Свято ❤️', title: 'Підсумок, шпаргалка і детектор свята', minutes: 3, component: Chapter8Summary },
]

const TOTAL_QUIZZES = 8
const STORAGE_KEY = 'nn-lecture-progress-v2'

const activeIdx = ref(0)
const completedIds = ref<number[]>([0])
const quizResults = ref<Record<number, boolean>>({})
const sidebarOpen = ref(typeof window !== 'undefined' ? window.innerWidth >= 1024 : true)

try {
  const raw = localStorage.getItem(STORAGE_KEY)
  if (raw) {
    const parsed = JSON.parse(raw) as { completedIds?: number[]; activeIdx?: number }
    if (Array.isArray(parsed.completedIds)) {
      completedIds.value = parsed.completedIds.filter((n) => Number.isInteger(n) && n >= 0 && n < chapters.length)
    }
    if (typeof parsed.activeIdx === 'number' && parsed.activeIdx >= 0 && parsed.activeIdx < chapters.length) {
      activeIdx.value = parsed.activeIdx
    }
  }
} catch {
  // Ignore localStorage parse errors
}

watch(
  [activeIdx, completedIds],
  () => {
    try {
      localStorage.setItem(
        STORAGE_KEY,
        JSON.stringify({ activeIdx: activeIdx.value, completedIds: completedIds.value })
      )
    } catch {
      // Ignore storage quota errors
    }
  },
  { deep: true }
)

const currentChapter = computed(() => chapters[activeIdx.value])
const prevChapterDef = computed(() => (activeIdx.value > 0 ? chapters[activeIdx.value - 1] : null))
const nextChapterDef = computed(() =>
  activeIdx.value < chapters.length - 1 ? chapters[activeIdx.value + 1] : null
)
const completedSet = computed(() => new Set(completedIds.value))
const progressPercent = computed(() => Math.round((completedIds.value.length / chapters.length) * 100))

const quizAnsweredCount = computed(() => Object.keys(quizResults.value).length)
const quizCorrectCount = computed(() => Object.values(quizResults.value).filter(Boolean).length)

function markCompleted(id: number) {
  if (!completedIds.value.includes(id)) {
    completedIds.value = [...completedIds.value, id]
  }
}

function goToChapter(idx: number) {
  if (idx < 0 || idx >= chapters.length) return
  markCompleted(activeIdx.value)
  activeIdx.value = idx
  markCompleted(idx)
  if (typeof window !== 'undefined' && window.innerWidth < 1024) {
    sidebarOpen.value = false
  }
  window.scrollTo({ top: 0, behavior: 'smooth' })
}

function prevChapter() {
  if (activeIdx.value > 0) goToChapter(activeIdx.value - 1)
}

function completeAndNext() {
  markCompleted(activeIdx.value)
  if (activeIdx.value < chapters.length - 1) {
    goToChapter(activeIdx.value + 1)
  }
}

function onQuizAnswered(correct: boolean) {
  quizResults.value = { ...quizResults.value, [activeIdx.value]: correct }
}

function onKeyDown(e: KeyboardEvent) {
  const tag = (e.target as HTMLElement | null)?.tagName
  if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') return
  if (e.key === 'ArrowRight') completeAndNext()
  else if (e.key === 'ArrowLeft') prevChapter()
}

onMounted(() => window.addEventListener('keydown', onKeyDown))
onUnmounted(() => window.removeEventListener('keydown', onKeyDown))
</script>

<template>
  <div class="min-h-screen bg-[#09090b] text-zinc-100 flex relative">
    <!-- Floating button when sidebar is collapsed -->
    <button
      v-if="!sidebarOpen"
      type="button"
      aria-label="Відкрити меню"
      class="fixed top-3 left-3 z-30 inline-flex items-center gap-2 rounded-lg border border-zinc-700 bg-[#0d0f14]/95 px-3 py-2 text-xs font-medium text-zinc-100 shadow-lg backdrop-blur-md hover:bg-zinc-800 transition-colors cursor-pointer"
      @click="sidebarOpen = true"
    >
      <PanelLeftOpen class="h-4 w-4 text-emerald-400" />
      <span>Меню</span>
    </button>

    <!-- Mobile Backdrop -->
    <div
      v-if="sidebarOpen"
      class="fixed inset-0 z-30 bg-black/60 lg:hidden"
      @click="sidebarOpen = false"
    />

    <!-- Togglable Left Sidebar -->
    <aside
      v-if="sidebarOpen"
      class="fixed inset-y-0 left-0 z-40 w-72 shrink-0 border-r border-zinc-800 bg-[#0d0f14] flex flex-col lg:sticky lg:top-0 lg:h-screen"
    >
      <!-- Sidebar Header -->
      <div class="p-4 border-b border-zinc-800/90 flex items-start justify-between gap-2">
        <div class="flex items-center gap-2.5 min-w-0">
          <div class="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg border border-emerald-500/40 bg-emerald-500/15 text-emerald-400">
            <BookOpen class="h-5 w-5" />
          </div>
          <div class="min-w-0">
            <h1 class="text-sm font-bold tracking-tight text-zinc-100 leading-snug">
              Нейронні мережі з нуля
            </h1>
            <p class="text-[11px] text-zinc-400 truncate">Інтерактивна лекція</p>
          </div>
        </div>
        <button
          type="button"
          aria-label="Згорнути меню"
          class="rounded-lg border border-zinc-800 bg-zinc-900 p-1.5 text-zinc-400 hover:bg-zinc-800 hover:text-zinc-100 cursor-pointer shrink-0"
          @click="sidebarOpen = false"
        >
          <PanelLeftClose class="h-4 w-4" />
        </button>
      </div>

      <!-- Progress & Quiz Stats -->
      <div class="p-4 border-b border-zinc-800/80 space-y-2.5">
        <div class="flex items-center justify-between text-xs">
          <span class="font-semibold text-zinc-200">Прогрес курсу</span>
          <span class="font-mono text-emerald-400 font-bold">{{ progressPercent }}%</span>
        </div>
        <div class="h-2 w-full overflow-hidden rounded-full bg-zinc-900 border border-zinc-800">
          <div
            class="h-full bg-emerald-500 transition-all duration-300"
            :style="{ width: `${progressPercent}%` }"
          />
        </div>
        <div class="flex flex-wrap items-center justify-between gap-2 pt-0.5">
          <UiBadge variant="success">
            {{ completedIds.length }} / {{ chapters.length }} розділів
          </UiBadge>
          <UiBadge variant="secondary" class="gap-1">
            <Trophy class="h-3 w-3 text-amber-400" />
            Тести: {{ quizCorrectCount }} / {{ TOTAL_QUIZZES }}
          </UiBadge>
        </div>
      </div>

      <!-- Chapter Navigation List -->
      <nav class="flex-1 overflow-y-auto p-3 space-y-1.5">
        <button
          v-for="ch in chapters"
          :key="ch.id"
          type="button"
          class="w-full flex items-center justify-between gap-2 rounded-xl border px-3 py-2.5 text-left transition-colors cursor-pointer"
          :class="
            activeIdx === ch.id
              ? 'border-emerald-500/60 bg-emerald-500/12 text-emerald-200'
              : 'border-zinc-800/80 bg-[#111318]/80 text-zinc-300 hover:bg-zinc-900 hover:border-zinc-700'
          "
          @click="goToChapter(ch.id)"
        >
          <div class="min-w-0">
            <div class="text-xs font-semibold truncate">{{ ch.short }}</div>
            <div class="flex items-center gap-1 text-[10px] text-zinc-500 mt-0.5">
              <Clock class="h-3 w-3" />
              <span>{{ ch.minutes }} хв</span>
            </div>
          </div>
          <CheckCircle2
            v-if="completedSet.has(ch.id)"
            class="h-4 w-4 shrink-0"
            :class="activeIdx === ch.id ? 'text-emerald-400' : 'text-emerald-500/70'"
          />
        </button>
      </nav>

      <!-- Sidebar Footer -->
      <div class="p-3 border-t border-zinc-800/90">
        <a
          href="../"
          class="w-full inline-flex items-center justify-center gap-2 rounded-lg border border-zinc-700 bg-zinc-900 px-3 py-2 text-xs font-medium text-zinc-200 hover:bg-zinc-800 transition-colors"
        >
          Компактне демо
          <ExternalLink class="h-3.5 w-3.5 text-zinc-400" />
        </a>
      </div>
    </aside>

    <!-- Main Chapter Content -->
    <main
      class="flex-1 min-w-0 px-4 sm:px-6 lg:px-8 pb-10 transition-all"
      :class="sidebarOpen ? 'pt-6' : 'pt-14'"
    >
      <div class="mx-auto max-w-6xl space-y-6">
        <component
          :is="currentChapter.component"
          :completed-count="completedIds.length"
          :total-chapters="chapters.length"
          :quiz-correct-count="quizCorrectCount"
          :quiz-answered-count="quizAnsweredCount"
          @quiz-answered="onQuizAnswered"
        />

        <!-- Bottom Prev/Next Navigation at the end of every page -->
        <div class="rounded-xl border border-zinc-800 bg-[#111318] p-4 flex flex-wrap items-center justify-between gap-3">
          <UiButton
            variant="outline"
            :disabled="!prevChapterDef"
            @click="prevChapter"
          >
            <ChevronLeft class="h-4 w-4" />
            <span v-if="prevChapterDef">Попередній: {{ prevChapterDef.short }}</span>
            <span v-else>Попередній</span>
          </UiButton>

          <span class="font-mono text-xs text-zinc-400">
            Розділ {{ activeIdx + 1 }} / {{ chapters.length }}
          </span>

          <UiButton
            v-if="nextChapterDef"
            @click="completeAndNext"
          >
            <span>Далі: {{ nextChapterDef.short }}</span>
            <ChevronRight class="h-4 w-4" />
          </UiButton>
          <UiButton
            v-else
            variant="secondary"
            @click="markCompleted(activeIdx)"
          >
            <CheckCircle2 class="h-4 w-4 text-emerald-400" />
            <span>Лекцію завершено</span>
          </UiButton>
        </div>
      </div>
    </main>
  </div>
</template>
