<script setup lang="ts">
import GradientBackpropDemo from '@/components/demos/GradientBackpropDemo.vue'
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
        <span class="text-xs font-semibold uppercase tracking-wider text-emerald-400">Розділ 6</span>
        <h2 class="text-2xl font-bold tracking-tight text-zinc-100">
          Backpropagation — це просто правило складеної функції (Chain Rule)
        </h2>
        <p class="text-sm text-zinc-300 leading-relaxed">
          Звідки ми дізнаємося, як сильно вага <MathFormula tex="w_1" /> у найпершому шарі впливає на фінальну помилку <MathFormula tex="L" /> в самому кінці?
          Нейронна мережа — це одна велика суперпозиція диференційовних функцій, тому працює головна теорема диференціального числення — <strong>правило диференціювання складеної функції (Chain Rule)</strong>.
        </p>
      </div>

      <div class="grid grid-cols-1 gap-3 md:grid-cols-4 text-xs">
        <div class="rounded-xl border border-zinc-800 bg-zinc-950/70 p-3 space-y-1">
          <div class="font-semibold text-zinc-100">1. Прямий прохід (Forward)</div>
          <p class="text-zinc-400">Рахуємо виходи шар за шаром від входу <MathFormula tex="x" /> до прогнозу <MathFormula tex="\hat{y}" /> і запам'ятовуємо проміжні активації.</p>
        </div>
        <div class="rounded-xl border border-zinc-800 bg-zinc-950/70 p-3 space-y-1">
          <div class="font-semibold text-amber-300">2. Помилка (Loss)</div>
          <p class="text-zinc-400">Порівнюємо <MathFormula tex="\hat{y}" /> з еталоном <MathFormula tex="y" /> через <MathFormula tex="L = (\hat{y}-y)^2" />.</p>
        </div>
        <div class="rounded-xl border border-zinc-800 bg-zinc-950/70 p-3 space-y-1">
          <div class="font-semibold text-emerald-300">3. Зворотний прохід (Backward)</div>
          <p class="text-zinc-400">Ідемо справа наліво й перемножуємо локальні похідні кожного вузла за Chain Rule.</p>
        </div>
        <div class="rounded-xl border border-zinc-800 bg-zinc-950/70 p-3 space-y-1">
          <div class="font-semibold text-sky-300">4. Оновлення ваг</div>
          <p class="text-zinc-400">Кожну вагу зсуваємо на <MathFormula tex="-\eta \frac{\partial L}{\partial w}" />.</p>
        </div>
      </div>

      <LectureCallout variant="warning" title="Затухання градієнта (Vanishing Gradient) із сигмоїдою">
        <p>
          У ланцюжку похідних для глибокого шару множиться похідна кожної проміжної активації <MathFormula tex="\sigma'(z_k)" />.
          Оскільки <MathFormula tex="\max \sigma'(z) = 0.25" />, у мережі з <MathFormula tex="20" /> шарів із сигмоїдою градієнт для першого шару стискається приблизно в:
          <MathFormula tex="0.25^{20} \approx 9.1 \times 10^{-13}" /> разів!
          Саме тому для дуже глибоких мереж (GPT, ResNet) у прихованих шарах сигмоїду замінили на <strong>ReLU</strong> (у якої похідна дорівнює <MathFormula tex="1" /> для <MathFormula tex="z > 0" />) і додали skip-connections.
        </p>
      </LectureCallout>

      <LectureCallout variant="try">
        <p>
          Натисніть <strong>«Виконати 1 крок навчання»</strong> кілька разів поспіль і подивіться, як на ваших очах
          оновлюються <MathFormula tex="w_1, w_2" />, прогноз <MathFormula tex="\hat{y}" /> наближається до цілі <MathFormula tex="y = 0.85" />, а помилка <MathFormula tex="L" /> зменшується!
        </p>
      </LectureCallout>
    </UiCard>

    <GradientBackpropDemo section="backprop" />

    <QuizCard
      question="Яка теорема математичного аналізу дозволяє обчислити похідну ∂L/∂w₁ для ваги в першому шарі через вихід останнього шару?"
      :options="[
        'Теорема Ролля про нуль похідної',
        'Правило диференціювання складеної функції (Chain Rule)',
        'Основна теорема алгебри',
        'Формула інтегрування частинами'
      ]"
      :correct-index="1"
      explanation="Нейронна мережа є суперпозицією функцій. Chain Rule розкладає ∂L/∂w₁ у добуток локальних похідних від виходу до першого шару, уникаючи повторних обчислень."
      @answered="(c) => emit('quiz-answered', c)"
    />
  </div>
</template>
