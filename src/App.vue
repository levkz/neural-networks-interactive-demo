<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { Brain, ChevronLeft, ChevronRight } from 'lucide-vue-next'
import MnistDemo from '@/components/demos/MnistDemo.vue'
import AdditionDemo from '@/components/demos/AdditionDemo.vue'
import SigmoidLossDemo from '@/components/demos/SigmoidLossDemo.vue'
import GradientBackpropDemo from '@/components/demos/GradientBackpropDemo.vue'
import MultiplicationDemo from '@/components/demos/MultiplicationDemo.vue'
import HolidayDemo from '@/components/demos/HolidayDemo.vue'
import UiButton from '@/components/ui/UiButton.vue'

const tabs = [
  { id: 0, short: '1. Цифри (MNIST)', title: 'Розпізнавання рукописних цифр', component: MnistDemo },
  { id: 1, short: '2. Додавання', title: 'Простий нейрон: додавання та віднімання', component: AdditionDemo },
  { id: 2, short: '3. Сигмоїда і Loss', title: 'Сигмоїдна функція, функція втрат та Learning Rate', component: SigmoidLossDemo },
  { id: 3, short: '4. Градієнт і Backprop', title: 'Локальні екстремуми, ∇L(W) та Backpropagation', component: GradientBackpropDemo },
  { id: 4, short: '5. Множення', title: 'Множення двох чисел та роль сигмоїди', component: MultiplicationDemo },
  { id: 5, short: '6. Свято ❤️', title: 'Фінальна нейронка: чи є слово «матаналіз»?', component: HolidayDemo },
] as const

const activeTab = ref(0)
const currentTab = computed(() => tabs[activeTab.value])

function prevTab() {
  if (activeTab.value > 0) activeTab.value -= 1
}

function nextTab() {
  if (activeTab.value < tabs.length - 1) activeTab.value += 1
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
  <div class="min-h-screen bg-[#09090b] text-zinc-100 flex flex-col">
    <!-- Top Header & Navigation -->
    <header class="sticky top-0 z-30 border-b border-zinc-800/90 bg-[#09090b]/90 backdrop-blur-md">
      <div class="mx-auto max-w-7xl px-4 py-3 flex flex-col gap-3">
        <div class="flex flex-wrap items-center justify-between gap-3">
          <div class="flex items-center gap-2.5">
            <div class="flex h-9 w-9 items-center justify-center rounded-lg border border-emerald-500/40 bg-emerald-500/15 text-emerald-400">
              <Brain class="h-5 w-5" />
            </div>
            <div>
              <h1 class="text-base sm:text-lg font-bold tracking-tight text-zinc-100">
                Матаналіз у нейронних мережах
              </h1>
              <p class="text-xs text-zinc-400">{{ currentTab.title }}</p>
            </div>
          </div>

          <div class="flex items-center gap-2">
            <UiButton size="sm" variant="outline" :disabled="activeTab === 0" @click="prevTab">
              <ChevronLeft class="h-4 w-4" />
              Назад
            </UiButton>
            <span class="font-mono text-xs text-zinc-400 px-1">{{ activeTab + 1 }} / {{ tabs.length }}</span>
            <UiButton size="sm" variant="outline" :disabled="activeTab === tabs.length - 1" @click="nextTab">
              Далі
              <ChevronRight class="h-4 w-4" />
            </UiButton>
          </div>
        </div>

        <!-- Numbered Tab Bar -->
        <nav class="flex gap-1.5 overflow-x-auto pb-0.5">
          <button
            v-for="tab in tabs"
            :key="tab.id"
            type="button"
            class="shrink-0 rounded-lg px-3 py-1.5 text-xs font-medium transition-colors cursor-pointer border"
            :class="
              activeTab === tab.id
                ? 'border-emerald-500/50 bg-emerald-500/15 text-emerald-300'
                : 'border-zinc-800 bg-zinc-900/60 text-zinc-400 hover:bg-zinc-800 hover:text-zinc-200'
            "
            @click="activeTab = tab.id"
          >
            {{ tab.short }}
          </button>
        </nav>
      </div>
    </header>

    <!-- Main Demo Content -->
    <main class="mx-auto w-full max-w-7xl flex-1 px-4 py-5">
      <component :is="currentTab.component" />
    </main>
  </div>
</template>
