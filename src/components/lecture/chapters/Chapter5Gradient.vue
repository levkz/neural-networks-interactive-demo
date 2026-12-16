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
        <span class="text-xs font-semibold uppercase tracking-wider text-emerald-400">Розділ 5</span>
        <h2 class="text-2xl font-bold tracking-tight text-zinc-100">
          Градієнтний спуск та ландшафт локальних екстремумів
        </h2>
        <p class="text-sm text-zinc-300 leading-relaxed">
          У базовому матаналізі для пошуку мінімуму ми прирівнюємо похідну до нуля: <MathFormula tex="f'(x) = 0" />.
          Але в нейронній мережі змінних не одна, а тисячі або мільярди — систему рівнянь <MathFormula tex="\nabla L(W) = \mathbf{0}" /> неможливо розв'язати аналітично.
          Тому ми не шукаємо дно «за формулою», а <strong>спускаємося туди поступово крок за кроком</strong>.
        </p>
      </div>

      <LectureCallout variant="math" title="Чому саме антиградієнт −∇L(W)?">
        <p>
          <strong>Градієнт</strong> — це вектор усіх частинних похідних функції втрат по кожній вазі:
          <MathFormula tex="\nabla L(W) = \left(\frac{\partial L}{\partial w_1},\; \frac{\partial L}{\partial w_2},\; \dots,\; \frac{\partial L}{\partial w_n}\right)" :display-mode="true" class="text-emerald-300" />
          Похідна за довільним одиничним напрямком <MathFormula tex="\mathbf{u}" /> дорівнює <MathFormula tex="\nabla L \cdot \mathbf{u} = \|\nabla L\| \cos\theta" />.
          Вона стає <strong>найменшою (найкрутіший спуск)</strong> при <MathFormula tex="\cos\theta = -1" />, тобто рівно в напрямку <MathFormula tex="-\nabla L(W)" />!
        </p>
      </LectureCallout>

      <div class="grid grid-cols-1 gap-3 md:grid-cols-3 text-xs">
        <div class="rounded-xl border border-zinc-800 bg-zinc-950/70 p-3.5 space-y-1">
          <div class="font-semibold text-amber-300">Локальні мінімуми та сідлові точки</div>
          <p class="text-zinc-400 leading-relaxed">
            Поверхня <MathFormula tex="L(W)" /> непукла. У сідлових точках <MathFormula tex="\nabla L = 0" />, але в одному напрямку схил іде вгору, а в іншому — вниз.
          </p>
        </div>
        <div class="rounded-xl border border-zinc-800 bg-zinc-950/70 p-3.5 space-y-1">
          <div class="font-semibold text-emerald-300">Стохастичний спуск (SGD)</div>
          <p class="text-zinc-400 leading-relaxed">
            Градієнт рахують не по всіх <MathFormula tex="60\,000" /> фото одразу, а по випадковому міні-батчу (напр., 128 штук). Легкий «шум» допомагає вистрибувати з сідлових точок.
          </p>
        </div>
        <div class="rounded-xl border border-zinc-800 bg-zinc-950/70 p-3.5 space-y-1">
          <div class="font-semibold text-sky-300">Оптимізатор Adam</div>
          <p class="text-zinc-400 leading-relaxed">
            Додає «інерцію» (momentum) та індивідуально підлаштовує розмір кроку для кожної ваги — саме ним навчена наша MNIST-модель.
          </p>
        </div>
      </div>

      <LectureCallout variant="try">
        <p>
          Клацніть на різні чверті 2D-карти контурів нижче й натисніть <strong>«Спуск»</strong>:
          спостерігайте, як залежно від стартової точки кулька сходиться до різних локальних або найглибшого глобального мінімуму (внизу ліворуч).
        </p>
      </LectureCallout>
    </UiCard>

    <GradientBackpropDemo section="gradient" />

    <QuizCard
      question="У якому напрямку потрібно змінювати вектор ваг W, щоб найшвидше зменшити функцію втрат L(W)?"
      :options="[
        'У напрямку градієнта +∇L(W)',
        'У напрямку антиградієнта −∇L(W)',
        'Перпендикулярно до градієнта',
        'У бік найближчого локального максимуму'
      ]"
      :correct-index="1"
      explanation="Градієнт ∇L(W) вказує напрямок найшвидшого зростання функції, тому протилежний вектор −∇L(W) задає напрямок найшвидшого спадання."
      @answered="(c) => emit('quiz-answered', c)"
    />
  </div>
</template>
