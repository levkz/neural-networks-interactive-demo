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
        <span class="text-xs font-semibold uppercase tracking-wider text-emerald-400">Розділ 4</span>
        <h2 class="text-2xl font-bold tracking-tight text-zinc-100">
          Як мережа оцінює помилку: Функція втрат (Loss) і Learning Rate
        </h2>
        <p class="text-sm text-zinc-300 leading-relaxed">
          Коли мережа має десятки тисяч ваг <MathFormula tex="W" />, як змусити її давати правильні відповіді?
          Перший крок — звести якість усієї мережі до <strong>одного-єдиного числа</strong>, функції втрат <MathFormula tex="L(W): \mathbb{R}^n \to \mathbb{R}" />.
          Чим менше значення <MathFormula tex="L(W)" />, тим точніші прогнози мережі на навчальних даних.
        </p>
      </div>

      <LectureCallout variant="math" title="Розшифровка формули MSE та роль m">
        <p>
          Для <MathFormula tex="m" /> навчальних прикладів (data points) середньоквадратична похибка записується так:
        </p>
        <MathFormula tex="L(W) = \frac{1}{m}\sum_{i=1}^{m}\bigl(\hat{y}_i - y_i\bigr)^2" :display-mode="true" class="text-emerald-300" />
        <p>
          Якщо на виході мережі кілька нейронів (як у MNIST з <MathFormula tex="10" /> цифрами), для кожної картинки додається сума квадратів різниць по всіх 10 виходах:
          <MathFormula tex="L(W) = \frac{1}{m}\sum_{i=1}^{m}\sum_{k=0}^{9}(\hat{y}_{i,k} - y_{i,k})^2" />, де правильна відповідь <MathFormula tex="\mathbf{y}_i" /> — one-hot вектор (одна <MathFormula tex="1" /> і дев'ять <MathFormula tex="0" />).
        </p>
        <p class="text-zinc-400">
          <em>Примітка:</em> для класифікації також часто використовують бінарну крос-ентропію <MathFormula tex="-[y\ln\hat{y} + (1-y)\ln(1-\hat{y})]" />, яка має ще чистіший градієнт із сигмоїдою.
        </p>
      </LectureCallout>

      <LectureCallout variant="try">
        <p>
          У симуляторі нижче протестуйте три пресети кроку навчання <MathFormula tex="\eta" /> (Learning Rate):
          подивіться, як при <MathFormula tex="\eta = 0.08" /> кулька повзе занадто повільно, при <MathFormula tex="\eta = 0.45" /> впевнено сходить у мінімум, а при <MathFormula tex="\eta = 2.05" /> розлітається в нескінченність!
        </p>
      </LectureCallout>
    </UiCard>

    <SigmoidLossDemo section="loss" />

    <QuizCard
      question="Що означає параметр m у формулі L(W) = (1/m) Σ (ŷᵢ − yᵢ)²?"
      :options="[
        'Кількість прихованих шарів у мережі',
        'Кількість навчальних прикладів (data points), по яких усереднюється похибка',
        'Максимально допустиме значення ваги',
        'Кількість епох навчання'
      ]"
      :correct-index="1"
      explanation="m — це кількість прикладів у датасеті або міні-батчі. Ділення на m дає середню помилку на один приклад, щоб масштаб градієнта не залежав від розміру вибірки."
      @answered="(c) => emit('quiz-answered', c)"
    />
  </div>
</template>
