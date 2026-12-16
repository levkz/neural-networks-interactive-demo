<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref } from 'vue'
import {
  Brain,
  ChevronLeft,
  ChevronRight,
  ExternalLink,
  PanelLeftClose,
  PanelLeftOpen,
} from 'lucide-vue-next'
import IntroDemo from '@/components/demos/IntroDemo.vue'
import MnistDemo from '@/components/demos/MnistDemo.vue'
import AdditionDemo from '@/components/demos/AdditionDemo.vue'
import SigmoidLossDemo from '@/components/demos/SigmoidLossDemo.vue'
import GradientBackpropDemo from '@/components/demos/GradientBackpropDemo.vue'
import MultiplicationDemo from '@/components/demos/MultiplicationDemo.vue'
import HolidayDemo from '@/components/demos/HolidayDemo.vue'
import UiButton from '@/components/ui/UiButton.vue'

const tabs = [
  { id: 0, short: '0. Вступ', title: 'Привітання, посилання та відео 3Blue1Brown', component: IntroDemo },
  { id: 1, short: '1. Цифри (MNIST)', title: 'Розпізнавання рукописних цифр', component: MnistDemo },
  { id: 2, short: '2. Додавання', title: 'Простий нейрон: додавання та віднімання', component: AdditionDemo },
  { id: 3, short: '3. Сигмоїда і Loss', title: 'Сигмоїдна функція, функція втрат та Learning Rate', component: SigmoidLossDemo },
  { id: 4, short: '4. Градієнт і Backprop', title: 'Локальні екстремуми, ∇L(W) та Backpropagation', component: GradientBackpropDemo },
  { id: 5, short: '5. Множення', title: 'Множення двох чисел та роль сигмоїди', component: MultiplicationDemo },
  { id: 6, short: '6. Свято ❤️', title: 'Фінальна нейронка: чи є слово «матаналіз»?', component: HolidayDemo },
] as const

const activeTab = ref(0)
const sidebarOpen = ref(typeof window !== 'undefined' ? window.innerWidth >= 1024 : true)

const currentTab = computed(() => tabs[activeTab.value])
const prevTabDef = computed(() => (activeTab.value > 0 ? tabs[activeTab.value - 1] : null))
const nextTabDef = computed(() => (activeTab.value < tabs.length - 1 ? tabs[activeTab.value + 1] : null))

function goToTab(idx: number) {
  if (idx < 0 || idx >= tabs.length) return
  activeTab.value = idx
  if (typeof window !== 'undefined' && window.innerWidth < 1024) {
    sidebarOpen.value = false
  }
  window.scrollTo({ top: 0, behavior: 'smooth' })
}

function prevTab() {
  if (activeTab.value > 0) goToTab(activeTab.value - 1)
}

function nextTab() {
  if (activeTab.value < tabs.length - 1) goToTab(activeTab.value + 1)
}

function onKeyDown(e: KeyboardEvent) {
  const tag = (e.target as HTMLElement | null)?.tagName
  if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') return
  if (e.key === 'ArrowRight') nextTab()
  else if (e.key === 'ArrowLeft') prevTab()
}

onMounted(() => window.addEventListener('keydown', onKeyDown))
onUnmounted(() => window.removeEventListener('keydown', onKeyDown))
</script>

<template>
  <div class="min-h-screen bg-[#09090b] text-zinc-100 flex relative">
    <!-- Floating toggle button when sidebar is collapsed -->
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
            <Brain class="h-5 w-5" />
          </div>
          <div class="min-w-0">
            <h1 class="text-sm font-bold tracking-tight text-zinc-100 leading-snug">
              Матаналіз у нейронних мережах
            </h1>
            <p class="text-[11px] text-zinc-400 truncate">{{ currentTab.title }}</p>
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

      <!-- Demo Sections Navigation -->
      <nav class="flex-1 overflow-y-auto p-3 space-y-1.5">
        <button
          v-for="tab in tabs"
          :key="tab.id"
          type="button"
          class="w-full rounded-xl border px-3 py-2.5 text-left transition-colors cursor-pointer"
          :class="
            activeTab === tab.id
              ? 'border-emerald-500/60 bg-emerald-500/12 text-emerald-200'
              : 'border-zinc-800/80 bg-[#111318]/80 text-zinc-300 hover:bg-zinc-900 hover:border-zinc-700'
          "
          @click="goToTab(tab.id)"
        >
          <div class="text-xs font-semibold truncate">{{ tab.short }}</div>
          <div class="text-[10px] text-zinc-500 truncate mt-0.5">{{ tab.title }}</div>
        </button>
      </nav>

      <!-- Sidebar Footer -->
      <div class="p-3 border-t border-zinc-800/90">
        <a
          href="./lecture/"
          class="w-full inline-flex items-center justify-center gap-2 rounded-lg border border-zinc-700 bg-zinc-900 px-3 py-2 text-xs font-medium text-zinc-200 hover:bg-zinc-800 transition-colors"
        >
          Інтерактивна лекція
          <ExternalLink class="h-3.5 w-3.5 text-zinc-400" />
        </a>
      </div>
    </aside>

    <!-- Main Demo Content -->
    <main
      class="flex-1 min-w-0 px-4 sm:px-6 lg:px-8 pb-10 transition-all"
      :class="sidebarOpen ? 'pt-6' : 'pt-14'"
    >
      <div class="mx-auto max-w-7xl space-y-6">
        <component :is="currentTab.component" />

        <!-- Bottom Prev/Next Navigation at the end of every page -->
        <div class="rounded-xl border border-zinc-800 bg-[#111318] p-4 flex flex-wrap items-center justify-between gap-3">
          <UiButton
            variant="outline"
            :disabled="!prevTabDef"
            @click="prevTab"
          >
            <ChevronLeft class="h-4 w-4" />
            <span v-if="prevTabDef">Попередня: {{ prevTabDef.short }}</span>
            <span v-else>Попередня</span>
          </UiButton>

          <span class="font-mono text-xs text-zinc-400">
            Частина {{ activeTab + 1 }} / {{ tabs.length }}
          </span>

          <UiButton
            :disabled="!nextTabDef"
            @click="nextTab"
          >
            <span v-if="nextTabDef">Наступна: {{ nextTabDef.short }}</span>
            <span v-else>Кінець демо</span>
            <ChevronRight class="h-4 w-4" />
          </UiButton>
        </div>
      </div>
    </main>
  </div>
</template>
