<script setup lang="ts">
import AdditionDemo from '@/components/demos/AdditionDemo.vue'
import LectureCallout from '@/components/lecture/LectureCallout.vue'
import QuizCard from '@/components/lecture/QuizCard.vue'
import MathFormula from '@/components/ui/MathFormula.vue'
import UiCard from '@/components/ui/UiCard.vue'

const emit = defineEmits<{
  'quiz-answered': [correct: boolean]
}>()
</script>

<template>
  <div class="space-y-6">
    <UiCard class="p-6 space-y-4">
      <div class="space-y-2">
        <span class="text-xs font-semibold uppercase tracking-wider text-emerald-400">Розділ 1</span>
        <h2 class="text-2xl font-bold tracking-tight text-zinc-100">
          Що таке нейрон і навіщо потрібні нейронні мережі?
        </h2>
        <p class="text-sm text-zinc-300 leading-relaxed">
          У класичному програмуванні ми самі пишемо точні правила <code class="rounded bg-zinc-900 px-1.5 py-0.5 text-emerald-300">if / else</code>.
          Але спробуйте написати правила, які відрізнять рукописну цифру «3» від «8» за мільйонами можливих почерків!
          Замість ручних правил нейронна мережа будує <strong>гнучку математичну функцію</strong> з тисячами параметрів, які підбираються автоматично на прикладах.
        </p>
      </div>

      <LectureCallout variant="math" title="Анатомія штучного нейрона">
        <p>
          Штучний нейрон приймає вектор вхідних чисел <MathFormula tex="x_1, x_2, \dots, x_n" />, множить кожне на свою
          <strong>вагу</strong> (weight) <MathFormula tex="w_i" />, додає поріг/зміщення (<strong>bias</strong>) <MathFormula tex="b" /> і пропускає суму через функцію активації <MathFormula tex="\varphi" />:
        </p>
        <MathFormula
          tex="z = w_1 x_1 + w_2 x_2 + \dots + w_n x_n + b = \sum_{i=1}^{n} w_i x_i + b, \qquad a = \varphi(z)"
          :display-mode="true"
          class="text-emerald-300"
        />
        <p>
          Якщо об'єднати багато нейронів у шар, обчислення записується одним матричним множенням:
          <MathFormula tex="\mathbf{a} = \varphi(W\mathbf{x} + \mathbf{b})" />.
        </p>
      </LectureCallout>

      <div class="grid grid-cols-1 gap-3 md:grid-cols-3 text-xs">
        <div class="rounded-xl border border-zinc-800 bg-zinc-950/70 p-3.5 space-y-1">
          <div class="font-semibold text-zinc-100">1. Вхідний шар (Input Layer)</div>
          <p class="text-zinc-400 leading-relaxed">
            Не містить ваг — це просто «сенсори», які передають вихідні числа задачі (наприклад, координати, температуру або яскравість пікселів).
          </p>
        </div>
        <div class="rounded-xl border border-zinc-800 bg-zinc-950/70 p-3.5 space-y-1">
          <div class="font-semibold text-zinc-100">2. Приховані шари (Hidden Layers)</div>
          <p class="text-zinc-400 leading-relaxed">
            Проміжні обчислювачі. Кожен нейрон шукає свою просту комбінацію ознак, а наступний шар комбінує їх у складніші патерни.
          </p>
        </div>
        <div class="rounded-xl border border-zinc-800 bg-zinc-950/70 p-3.5 space-y-1">
          <div class="font-semibold text-zinc-100">3. Вихідний шар (Output Layer)</div>
          <p class="text-zinc-400 leading-relaxed">
            Фінальна відповідь мережі: одне число для регресії або вектор впевненостей по кожному класу (наприклад, 10 нейронів для цифр 0–9).
          </p>
        </div>
      </div>

      <LectureCallout variant="try">
        <p>
          1. У лабораторії нижче натисніть <strong>«Віднімання (x₁ − x₂)»</strong> і зверніть увагу на колір ребер:
          <span class="text-emerald-400 font-medium">зелений</span> означає додатну вагу (<MathFormula tex="w_1 = +1" />),
          <span class="text-red-400 font-medium">червоний</span> — від'ємну (<MathFormula tex="w_2 = -1" />).
        </p>
        <p>
          2. Клікніть або потягніть прямо на графі капсулу ваги чи зміщення <MathFormula tex="b" />, щоб побачити, як вони миттєво змінюють вихід <MathFormula tex="y" />.
        </p>
      </LectureCallout>
    </UiCard>

    <!-- Embedded Interactive Lab -->
    <AdditionDemo />

    <QuizCard
      question="Що відбудеться з виходом лінійного нейрона y = w₁x₁ + w₂x₂ + b, якщо вагу w₂ встановити рівною 0?"
      :options="[
        'Нейрон почне ігнорувати вхід x₂',
        'Нейрон автоматично перемножить x₁ на b',
        'Вихід y завжди стане рівним 0',
        'Складеться нелінійна функція'
      ]"
      :correct-index="0"
      explanation="При w₂ = 0 доданок w₂·x₂ зникає (ребро стає чорним), тобто частинна похідна ∂y/∂x₂ = 0, і вхід x₂ більше ніяк не впливає на результат."
      @answered="(c) => emit('quiz-answered', c)"
    />
  </div>
</template>
