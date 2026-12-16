<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'
import {
  BookOpen,
  CheckCircle2,
  ChevronLeft,
  ChevronRight,
  Clock,
  ExternalLink,
  Menu,
  Trophy,
  X,
} from 'lucide-vue-next'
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
  { id: 0, short: '1. Нейрони та шари', title: 'Що таке нейрон і навіщо потрібні нейромережі?', minutes: 3, component: Chapter1Neuron },
  { id: 1, short: '2. Сигмоїда σ(z)', title: 'Нелінійність та Сигмоїда', minutes: 4, component: Chapter2Activation },
  { id: 2, short: '3. Множення чисел', title: 'Сила нелінійності: множення двох чисел', minutes: 4, component: Chapter3Nonlinearity },
  { id: 3, short: '4. Loss та η', title: 'Функція втрат і Learning Rate', minutes: 3, component: Chapter4LossLr },
  { id: 4, short: '5. Градієнтний спуск', title: 'Градієнтний спуск та екстремуми', minutes: 4, component: Chapter5Gradient },
  { id: 5, short: '6. Backpropagation', title: 'Backpropagation і Chain Rule', minutes: 4, component: Chapter6Backprop },
  { id: 6, short: '7. Цифри (MNIST)', title: 'Розпізнавання рукописних цифр', minutes: 5, component: Chapter7Mnist },
  { id: 7, short: '8. Підсумок і Свято ❤️', title: 'Підсумок, шпаргалка і детектор свята', minutes: 3, component: Chapter8Summary },
]

const STORAGE_KEY = 'nn-lecture-progress-v1'

const activeIdx = ref(0)
const completedIds = ref<number[]>([0])
const quizResults = ref<Record<number, boolean>>({})
const mobileMenuOpen = ref(false)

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
  mobileMenuOpen.value = false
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
  <div class="min-h-screen bg-[#09090b] text-zinc-100 flex flex-col">
    <!-- Sticky Header -->
    <header class="sticky top-0 z-30 border-b border-zinc-800/90 bg-[#09090b]/95 backdrop-blur-md">
      <div class="mx-auto max-w-[1440px] px-4 py-3 flex flex-wrap items-center justify-between gap-3">
        <div class="flex items-center gap-3">
          <button
            type="button"
            class="lg:hidden inline-flex h-9 w-9 items-center justify-center rounded-lg border border-zinc-800 bg-zinc-900 text-zinc-200 hover:bg-zinc-800 cursor-pointer"
            aria-label="Меню розділів"
            @click="mobileMenuOpen = !mobileMenuOpen"
          >
            <component :is="mobileMenuOpen ? X : Menu" class="h-4 w-4" />
          </button>

          <div class="flex h-9 w-9 items-center justify-center rounded-lg border border-emerald-500/40 bg-emerald-500/15 text-emerald-400">
            <BookOpen class="h-5 w-5" />
          </div>
          <div>
            <h1 class="text-sm sm:text-base font-bold tracking-tight text-zinc-100">
              Інтерактивна лекція: Нейронні мережі з нуля
            </h1>
            <p class="text-xs text-zinc-400 hidden sm:block">{{ currentChapter.title }}</p>
          </div>
        </div>

        <div class="flex flex-wrap items-center gap-2">
          <UiBadge variant="success">
            Прогрес: {{ completedIds.length }} / {{ chapters.length }} розділів
          </UiBadge>
          <UiBadge variant="secondary" class="gap-1">
            <Trophy class="h-3 w-3 text-amber-400" />
            Тести: {{ quizCorrectCount }} / {{ chapters.length }}
          </UiBadge>
          <a
            href="../"
            class="inline-flex items-center gap-1.5 rounded-lg border border-zinc-700 bg-zinc-900 px-3 py-1.5 text-xs font-medium text-zinc-200 hover:bg-zinc-800 transition-colors"
          >
            Компактне демо
            <ExternalLink class="h-3 w-3 text-zinc-400" />
          </a>
        </div>
      </div>
    </header>

    <!-- Responsive Two-Column Layout -->
    <div class="mx-auto w-full max-w-[1440px] flex-1 px-4 py-6 flex gap-6 relative">
      <!-- Left Sidebar (Desktop sticky + Mobile drawer) -->
      <aside
        :class="
          mobileMenuOpen
            ? 'fixed inset-y-0 left-0 z-40 w-72 bg-[#09090b] border-r border-zinc-800 p-4 pt-20 overflow-y-auto shadow-2xl lg:static lg:z-auto lg:p-0 lg:pt-0 lg:border-r-0 lg:bg-transparent lg:shadow-none'
            : 'hidden lg:block lg:w-72 shrink-0'
        "
      >
        <div class="lg:sticky lg:top-20 space-y-4">
          <!-- Progress Card -->
          <div class="rounded-xl border border-zinc-800 bg-[#111318] p-4 space-y-2.5">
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
            <div class="text-[11px] text-zinc-500">
              Загальний час: ~30 хв з інтерактивними дослідами
            </div>
          </div>

          <!-- Chapter List -->
          <nav class="space-y-1.5">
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
        </div>
      </aside>

      <!-- Mobile Drawer Backdrop -->
      <div
        v-if="mobileMenuOpen"
        class="fixed inset-0 z-30 bg-black/60 lg:hidden"
        @click="mobileMenuOpen = false"
      />

      <!-- Main Chapter Content -->
      <main class="flex-1 min-w-0 space-y-6">
        <component
          :is="currentChapter.component"
          :completed-count="completedIds.length"
          :total-chapters="chapters.length"
          :quiz-correct-count="quizCorrectCount"
          :quiz-answered-count="quizAnsweredCount"
          @quiz-answered="onQuizAnswered"
        />

        <!-- Chapter Footer Navigation -->
        <div class="flex flex-wrap items-center justify-between gap-3 border-t border-zinc-800 pt-5 pb-8">
          <UiButton
            variant="outline"
            :disabled="activeIdx === 0"
            @click="prevChapter"
          >
            <ChevronLeft class="h-4 w-4" />
            Попередній розділ
          </UiButton>

          <span class="font-mono text-xs text-zinc-500">
            Розділ {{ activeIdx + 1 }} із {{ chapters.length }}
          </span>

          <UiButton
            v-if="activeIdx < chapters.length - 1"
            @click="completeAndNext"
          >
            Завершити розділ і далі
            <ChevronRight class="h-4 w-4" />
          </UiButton>
          <UiButton
            v-else
            variant="secondary"
            @click="markCompleted(activeIdx)"
          >
            <CheckCircle2 class="h-4 w-4 text-emerald-400" />
            Лекцію завершено
          </UiButton>
        </div>
      </main>
    </div>
  </div>
</template>
