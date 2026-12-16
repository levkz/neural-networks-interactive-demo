<script setup lang="ts">
import { Award } from 'lucide-vue-next'
import HolidayDemo from '@/components/demos/HolidayDemo.vue'
import LectureCallout from '@/components/lecture/LectureCallout.vue'
import QuizCard from '@/components/lecture/QuizCard.vue'
import MathFormula from '@/components/ui/MathFormula.vue'
import UiCard from '@/components/ui/UiCard.vue'

defineProps<{
  completedCount: number
  totalChapters: number
  quizCorrectCount: number
  quizAnsweredCount: number
}>()

const emit = defineEmits<{
  'quiz-answered': [correct: boolean]
}>()
</script>

<template>
  <div class="space-y-6">
    <UiCard class="p-6 space-y-4">
      <div class="space-y-2">
        <span class="text-xs font-semibold uppercase tracking-wider text-emerald-400">Розділ 8 · Підсумок</span>
        <h2 class="text-2xl font-bold tracking-tight text-zinc-100">
          Повна карта: як матаналіз створює штучний інтелект
        </h2>
        <p class="text-sm text-zinc-300 leading-relaxed">
          Ви пройшли шлях від одного лінійного нейрона до справжньої мережі на 25 818 параметрів, яка розпізнає рукописні цифри.
          Ось коротка шпаргалка того, як кожна ідея в нейронних мережах перекладається на мову математичного аналізу:
        </p>
      </div>

      <!-- Summary Table -->
      <div class="overflow-x-auto rounded-xl border border-zinc-800 bg-zinc-950/70">
        <table class="w-full text-left text-xs">
          <thead class="border-b border-zinc-800 bg-zinc-900/70 text-zinc-300">
            <tr>
              <th class="px-4 py-2.5">Концепція нейронних мереж</th>
              <th class="px-4 py-2.5">Інструмент матаналізу / алгебри</th>
              <th class="px-4 py-2.5">Навіщо це потрібно</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-zinc-800/70 text-zinc-400">
            <tr>
              <td class="px-4 py-2.5 font-semibold text-zinc-100">Один нейрон і шари</td>
              <td class="px-4 py-2.5">Скалярний добуток і матриці <MathFormula tex="W\mathbf{x}+\mathbf{b}" /></td>
              <td class="px-4 py-2.5">Зважена комбінація вхідних ознак</td>
            </tr>
            <tr>
              <td class="px-4 py-2.5 font-semibold text-emerald-300">Сигмоїда <MathFormula tex="\sigma(z)" /></td>
              <td class="px-4 py-2.5">Логістичне ДР, похідна <MathFormula tex="\sigma(1-\sigma)" />, первісна Softplus</td>
              <td class="px-4 py-2.5">Дає нелінійність та гладкість для навчання</td>
            </tr>
            <tr>
              <td class="px-4 py-2.5 font-semibold text-sky-300">Функція втрат <MathFormula tex="L(W)" /></td>
              <td class="px-4 py-2.5">Функція багатьох змінних <MathFormula tex="\mathbb{R}^n \to \mathbb{R}" /></td>
              <td class="px-4 py-2.5">Вимірює помилку всієї мережі одним числом</td>
            </tr>
            <tr>
              <td class="px-4 py-2.5 font-semibold text-amber-300">Навчання (Gradient Descent)</td>
              <td class="px-4 py-2.5">Локальні екстремуми, частинні похідні, <MathFormula tex="-\nabla L(W)" /></td>
              <td class="px-4 py-2.5">Ітеративний спуск у бік зменшення помилки</td>
            </tr>
            <tr>
              <td class="px-4 py-2.5 font-semibold text-violet-300">Backpropagation</td>
              <td class="px-4 py-2.5">Похідна складеної функції (Chain Rule)</td>
              <td class="px-4 py-2.5">Швидко знаходить внесок кожної ваги в глибині</td>
            </tr>
          </tbody>
        </table>
      </div>

      <LectureCallout variant="intuition" title="Бонус: один нейрон як логічний вентиль «І» (AND)">
        <p>
          У фінальній лабораторній нижче кожна з 9 позицій слова перевіряє свою літеру: <MathFormula tex="x_i = 1" />, якщо літера на місці <MathFormula tex="i" /> збігається зі словом <strong>«матаналіз»</strong>.
          Задавши ваги <MathFormula tex="w_i = 10" /> та поріг <MathFormula tex="b = -85" />, ми отримуємо суворий логічний замок: лише коли активні всі 9 нейронів (<MathFormula tex="9 \cdot 10 - 85 = +5" />), вихід стає <strong>1 (Свято ❤️)</strong>!
        </p>
      </LectureCallout>
    </UiCard>

    <HolidayDemo />

    <QuizCard
      question="Який мінімальний зсув b (при вагах w₁..w₉ = 10) потрібен, щоб нейрон давав 1 (σ(z) > 0.5) лише тоді, коли збіглися ВСІ 9 літер, і 0 при 8 збігах?"
      :options="[
        'b = 0',
        'Будь-яке b в інтервалі (−90, −80), наприклад b = −85',
        'b = −50',
        'b = +85'
      ]"
      :correct-index="1"
      explanation="При 8 збігах зважена сума дорівнює 80, а при 9 збігах — 90. Поріг σ(z) = 0.5 проходить при z = 0, тож зміщення b = −85 робить 80 − 85 = −5 (< 0 → 0) та 90 − 85 = +5 (> 0 → 1)."
      @answered="(c) => emit('quiz-answered', c)"
    />

    <!-- Lecture Completion Banner -->
    <UiCard class="p-5 border-emerald-500/40 bg-emerald-950/15 flex flex-wrap items-center justify-between gap-4">
      <div class="flex items-center gap-3.5">
        <div class="flex h-12 w-12 items-center justify-center rounded-xl border border-emerald-500/40 bg-emerald-500/15 text-emerald-400">
          <Award class="h-6 w-6" />
        </div>
        <div>
          <h3 class="text-base font-bold text-zinc-100">Прогрес інтерактивної лекції</h3>
          <p class="text-xs text-zinc-300">
            Переглянуто розділів: <strong class="text-emerald-300">{{ completedCount }} / {{ totalChapters }}</strong> ·
            Правильних відповідей у вікторинах: <strong class="text-emerald-300">{{ quizCorrectCount }} / {{ quizAnsweredCount }}</strong>
          </p>
        </div>
      </div>
      <div class="text-xs text-zinc-400">
        Дякуємо за увагу! Можете повернутися до будь-якого розділу в меню ліворуч.
      </div>
    </UiCard>
  </div>
</template>
