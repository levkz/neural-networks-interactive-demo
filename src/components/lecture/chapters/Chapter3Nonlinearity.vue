<script setup lang="ts">
import MultiplicationDemo from '@/components/demos/MultiplicationDemo.vue'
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
        <span class="text-xs font-semibold uppercase tracking-wider text-emerald-400">Розділ 3</span>
        <h2 class="text-2xl font-bold tracking-tight text-zinc-100">
          Сила нелінійності: як мережа вчиться перемножувати числа
        </h2>
        <p class="text-sm text-zinc-300 leading-relaxed">
          Ми бачили, що один лінійний нейрон легко обчислює <MathFormula tex="x_1 + x_2" /> та <MathFormula tex="x_1 - x_2" />.
          Але спробуймо навчити мережу множити два <em>змінних</em> входи: <MathFormula tex="f(x_1, x_2) = x_1 \cdot x_2" />.
          Геометрично це не площина, а вигнута сідлоподібна поверхня (гіперболічний параболоїд).
        </p>
      </div>

      <LectureCallout variant="math" title="Універсальна апроксимація та «трюк із квадратами»">
        <p>
          У математиці добре відома тотожність поляризації:
          <MathFormula tex="x_1 \cdot x_2 = \frac{(x_1 + x_2)^2 - (x_1 - x_2)^2}{4}" :display-mode="true" class="text-emerald-300" />
          Навіть якщо в нас немає функції <MathFormula tex="z^2" />, достатньо взяти <strong>4 прихованих нейрони із сигмоїдою</strong>:
          два з них комбінують <MathFormula tex="x_1 + x_2" /> з протилежними знаками, а інші два — <MathFormula tex="x_1 - x_2" />.
          У околі нуля кривизна суми двох симетричних сигмоїд поводить себе подібно до параболи!
        </p>
        <p class="text-zinc-400">
          Саме на цьому ґрунтується <strong>Теорема про універсальну апроксимацію</strong> (Cybenko, 1989):
          один прихований шар із нелінійною активацією на кшталт <MathFormula tex="\sigma(z)" /> здатен наблизити будь-яку неперервну функцію на компактній множині з довільною точністю.
        </p>
      </LectureCallout>

      <LectureCallout variant="try">
        <p>
          1. Увімкніть режим <strong>«Без сигмоїди (Лінійна)»</strong> і натисніть <strong>«Навчити в браузері»</strong> —
          подивіться на теплову карту: мережа застрягає на пласкій поверхні з високою помилкою <MathFormula tex="\text{MSE} \approx 2.78" />.
        </p>
        <p>
          2. Натисніть <strong>«Навчені ваги (Sigmoid)»</strong> — одразу побачите вигнуте «сідло» з точністю <MathFormula tex="\text{MSE} \approx 0.002" />!
        </p>
      </LectureCallout>
    </UiCard>

    <MultiplicationDemo />

    <QuizCard
      question="Чому 2-шарова мережа без функції активації не може точно відтворити функцію y = x₁ · x₂ на квадраті [−2, 2]²?"
      :options="[
        'Тому що в неї замало бітів памʼяті',
        'Тому що будь-яка композиція лінійних шарів дає лише площину ax₁ + bx₂ + c',
        'Тому що вхідні числа мають бути додатними',
        'Тому що градієнтний спуск працює тільки для класифікації'
      ]"
      :correct-index="1"
      explanation="Лінійна комбінація лінійних функцій завжди лишається афінною (площиною). Оскільки поверхня x₁·x₂ має ненульову кривизну, найкраща площина на симетричному квадраті [−2, 2]² — це просто площина y = 0."
      @answered="(c) => emit('quiz-answered', c)"
    />
  </div>
</template>
