<script setup lang="ts">
import MnistDemo from '@/components/demos/MnistDemo.vue'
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
        <span class="text-xs font-semibold uppercase tracking-wider text-emerald-400">Розділ 7</span>
        <h2 class="text-2xl font-bold tracking-tight text-zinc-100">
          Реальна задача: розпізнавання рукописних цифр (MNIST)
        </h2>
        <p class="text-sm text-zinc-300 leading-relaxed">
          Зберімо все вивчене разом! Чорно-біле зображення цифри <MathFormula tex="28 \times 28" /> пікселів розгортається у вектор із <MathFormula tex="784" /> чисел від <MathFormula tex="0" /> до <MathFormula tex="1" />.
          Пройшовши два прихованих шари, сигнал приходить на <MathFormula tex="10" /> вихідних нейронів — по одному для кожної цифри від <MathFormula tex="0" /> до <MathFormula tex="9" />.
        </p>
      </div>

      <div class="grid grid-cols-1 gap-3 md:grid-cols-3 text-xs">
        <div class="rounded-xl border border-zinc-800 bg-zinc-950/70 p-3.5 space-y-1">
          <div class="font-semibold text-zinc-100">Скільки тут параметрів?</div>
          <p class="text-zinc-400 leading-relaxed">
            Архітектура <span class="font-mono text-zinc-200">784 → 32 → 16 → 10</span> має
            <MathFormula tex="(784\cdot 32 + 32) + (32\cdot 16 + 16) + (16\cdot 10 + 10) = 25\,818" /> параметрів, які одночасно оптимізуються градієнтним спуском!
          </p>
        </div>
        <div class="rounded-xl border border-zinc-800 bg-zinc-950/70 p-3.5 space-y-1">
          <div class="font-semibold text-emerald-300">Ієрархія ознак по шарах</div>
          <p class="text-zinc-400 leading-relaxed">
            Перший шар шукає прості штрихи (<MathFormula tex="W_1" />), другий комбінує їх у дуги та перетини (<MathFormula tex="W_2 W_1" />), а вихідний шар збирає цілісні контури цифр (<MathFormula tex="W_3 W_2 W_1" />).
          </p>
        </div>
        <div class="rounded-xl border border-zinc-800 bg-zinc-950/70 p-3.5 space-y-1">
          <div class="font-semibold text-sky-300">Train / Test та узагальнення</div>
          <p class="text-zinc-400 leading-relaxed">
            Модель навчено на <MathFormula tex="60\,000" /> картинок із випадковим зсувом на <MathFormula tex="\pm 1" /> піксель (аугментація), щоб вона не «зазубрювала» (overfitting), і перевірено на <MathFormula tex="10\,000" /> нових цифрах: точність <strong>97.01%</strong>.
          </p>
        </div>
      </div>

      <LectureCallout variant="try">
        <p>
          1. Намалюйте свою цифру на дошці або виберіть приклад MNIST нижче — зверніть увагу на прев'ю <MathFormula tex="28\times 28" /> (центр мас автоматично вирівнюється!).
        </p>
        <p>
          2. Поперемикайте <strong>«Прихований шар 1»</strong>, <strong>«Прихований шар 2»</strong> та <strong>«Вихідний шар»</strong> у секції 28×28-проекцій або наведіть мишкою на нейрони на графі, щоб побачити, як складаються образи цифр.
        </p>
      </LectureCallout>
    </UiCard>

    <MnistDemo />

    <QuizCard
      question="Навіщо під час підготовки моделі MNIST ми розбили 70 000 зображень на 60 000 навчальних і 10 000 тестових?"
      :options="[
        'Щоб компʼютер швидше рахував похідну сигмоїди',
        'Щоб перевірити здатність мережі узагальнювати на нових, не бачених під час навчання цифрах',
        'Тому що в JSON поміщається лише 60 000 картинок',
        'Щоб зменшити кількість нейронів у вхідному шарі'
      ]"
      :correct-index="1"
      explanation="Мережа може просто запамʼятати навчальні приклади (перенавчання / overfitting). Чесна перевірка на окремих 10 000 тестових зображеннях (97.01%) показує реальну якість розпізнавання нових почерків."
      @answered="(c) => emit('quiz-answered', c)"
    />
  </div>
</template>
