<script setup lang="ts">
import SigmoidLossDemo from '@/components/demos/SigmoidLossDemo.vue'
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
        <span class="text-xs font-semibold uppercase tracking-wider text-emerald-400">Розділ 2</span>
        <h2 class="text-2xl font-bold tracking-tight text-zinc-100">
          Навіщо потрібна нелінійність та чим особлива Сигмоїда <MathFormula tex="\sigma(z)" />?
        </h2>
        <p class="text-sm text-zinc-300 leading-relaxed">
          Уявіть, що ми поставили 10 шарів нейронів один за одним, але не додали жодної нелінійної функції активації.
          У лінійній алгебрі композиція лінійних перетворень — завжди одне лінійне перетворення:
          <MathFormula tex="W_2(W_1 \mathbf{x} + \mathbf{b}_1) + \mathbf{b}_2 = (W_2 W_1)\mathbf{x} + (W_2\mathbf{b}_1 + \mathbf{b}_2)" />.
          Тобто 100 лінійних шарів мають рівно таку саму виразну силу, як один єдиний шар!
        </p>
      </div>

      <LectureCallout variant="warning" title="Чому не підходить проста сходинка (0 або 1)?">
        <p>
          Перший перцептрон 1957 року використовував порогову функцію <MathFormula tex="H(z) = [z \ge 0]" />.
          Проблема з погляду матаналізу: її похідна скрізь дорівнює <MathFormula tex="0" />, а в точці <MathFormula tex="z=0" /> взагалі не існує.
          Якщо мала зміна ваги ніяк не змінює вихід, ми не знаємо, у який бік її підкручувати під час навчання!
        </p>
      </LectureCallout>

      <LectureCallout variant="math" title="Три погляди на сигмоїду">
        <p>
          Сигмоїда <MathFormula tex="\sigma(z) = \frac{1}{1+e^{-z}}" /> — це гладке «S»-подібне згладжування сходинки, що відображає <MathFormula tex="\mathbb{R} \to (0, 1)" />.
          Її можна вивести двома класичними способами:
        </p>
        <ul class="list-disc pl-5 space-y-1 text-zinc-300">
          <li>
            <strong>Із логарифму шансів (log-odds):</strong> припускаємо <MathFormula tex="\ln\frac{p}{1-p} = z" /> й розв'язуємо відносно <MathFormula tex="p" />.
          </li>
          <li>
            <strong>Із диференціального рівняння логістичного росту:</strong> розв'язуємо <MathFormula tex="y' = y(1-y)" /> з умовою <MathFormula tex="y(0) = \frac{1}{2}" /> методом відокремлення змінних.
          </li>
        </ul>
      </LectureCallout>

      <!-- Compact comparison table -->
      <div class="overflow-x-auto rounded-xl border border-zinc-800 bg-zinc-950/70">
        <table class="w-full text-left text-xs">
          <thead class="border-b border-zinc-800 bg-zinc-900/70 text-zinc-300">
            <tr>
              <th class="px-4 py-2.5">Функція активації</th>
              <th class="px-4 py-2.5">Формула</th>
              <th class="px-4 py-2.5">Діапазон</th>
              <th class="px-4 py-2.5">Головна особливість</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-zinc-800/70 text-zinc-400">
            <tr>
              <td class="px-4 py-2.5 font-semibold text-emerald-300">Sigmoid</td>
              <td class="px-4 py-2.5"><MathFormula tex="\frac{1}{1+e^{-z}}" /></td>
              <td class="px-4 py-2.5 font-mono">(0, 1)</td>
              <td class="px-4 py-2.5">Інтерпретується як ймовірність; <MathFormula tex="\sigma' = \sigma(1-\sigma)" /></td>
            </tr>
            <tr>
              <td class="px-4 py-2.5 font-semibold text-zinc-200">Tanh</td>
              <td class="px-4 py-2.5"><MathFormula tex="\frac{e^z - e^{-z}}{e^z + e^{-z}}" /></td>
              <td class="px-4 py-2.5 font-mono">(−1, 1)</td>
              <td class="px-4 py-2.5">Центрована навколо нуля, але теж насичується на краях</td>
            </tr>
            <tr>
              <td class="px-4 py-2.5 font-semibold text-sky-300">ReLU</td>
              <td class="px-4 py-2.5"><MathFormula tex="\max(0, z)" /></td>
              <td class="px-4 py-2.5 font-mono">[0, +∞)</td>
              <td class="px-4 py-2.5">Стандарт для глибоких мереж; гладкий аналог — Softplus <MathFormula tex="\ln(1+e^z)" /></td>
            </tr>
          </tbody>
        </table>
      </div>

      <LectureCallout variant="try">
        <p>
          Посуньте повзунок <strong>«Точка z»</strong> від <MathFormula tex="-6" /> до <MathFormula tex="+6" /> і подивіться на дотичну та жовту криву <MathFormula tex="\sigma'(z)" />:
          помітьте, що максимальний нахил <MathFormula tex="0.25" /> досягається рівно в <MathFormula tex="z = 0" />, а на краях похідна падає майже до <MathFormula tex="0" />.
        </p>
      </LectureCallout>
    </UiCard>

    <SigmoidLossDemo section="sigmoid" />

    <QuizCard
      question="Чому в глибоких мережах похідна σ'(z) = σ(z)(1 − σ(z)) може створювати проблему при дуже великих |z|?"
      :options="[
        'Похідна стає відʼємною і ламає градієнт',
        'Похідна прямує до 0, тому ваги припиняють оновлюватися (насичення)',
        'Значення σ(z) виходить за межі (0, 1)',
        'Сигмоїда стає лінійною функцією'
      ]"
      :correct-index="1"
      explanation="Коли |z| велике, σ(z) наближається до 0 або 1, тож добуток σ(z)(1 − σ(z)) ≈ 0. Крім того, максимум σ'(z) = 0.25 при z = 0, що в глибоких ланцюгах спричиняє затухання градієнта."
      @answered="(c) => emit('quiz-answered', c)"
    />
  </div>
</template>
