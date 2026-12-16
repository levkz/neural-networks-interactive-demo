<script setup lang="ts">
import { computed, ref } from 'vue'
import { forwardPass, type LayerParams } from '@/lib/nn'
import NeuralNetworkViz, { type BiasUpdatePayload, type WeightUpdatePayload } from '@/components/NeuralNetworkViz.vue'
import UiCard from '@/components/ui/UiCard.vue'
import UiButton from '@/components/ui/UiButton.vue'
import UiSlider from '@/components/ui/UiSlider.vue'
import UiBadge from '@/components/ui/UiBadge.vue'
import MathFormula from '@/components/ui/MathFormula.vue'

const x1 = ref(4)
const x2 = ref(2.5)
const w1 = ref(1)
const w2 = ref(1)
const bias = ref(0)

const layers = computed<LayerParams[]>(() => [
  {
    weights: [[w1.value, w2.value]],
    biases: [bias.value],
    activation: 'linear',
  },
])

const forwardResult = computed(() => forwardPass([x1.value, x2.value], layers.value))
const outputVal = computed(() => forwardResult.value.activations[1]?.[0] ?? 0)

function setPreset(newW1: number, newW2: number, newBias = 0) {
  w1.value = newW1
  w2.value = newW2
  bias.value = newBias
}

function onUpdateWeight(payload: WeightUpdatePayload) {
  if (payload.layerIdx === 0 && payload.toIdx === 0) {
    if (payload.fromIdx === 0) w1.value = payload.value
    else if (payload.fromIdx === 1) w2.value = payload.value
  }
}

function onUpdateBias(payload: BiasUpdatePayload) {
  if (payload.layerIdx === 0 && payload.nodeIdx === 0) {
    bias.value = payload.value
  }
}

const formulaTex = computed(() => {
  const s1 = w1.value.toFixed(1)
  const s2 = w2.value >= 0 ? `+ ${w2.value.toFixed(1)}` : `- ${Math.abs(w2.value).toFixed(1)}`
  const sb = bias.value >= 0 ? `+ ${bias.value.toFixed(1)}` : `- ${Math.abs(bias.value).toFixed(1)}`
  return `y = (${s1}) \\cdot (${x1.value.toFixed(1)}) ${s2} \\cdot (${x2.value.toFixed(1)}) ${sb} = ${outputVal.value.toFixed(2)}`
})
</script>

<template>
  <div class="space-y-5">
    <div class="grid grid-cols-1 gap-4 lg:grid-cols-12">
      <!-- Controls -->
      <UiCard class="p-5 lg:col-span-5 space-y-5">
        <div class="flex items-start justify-between gap-2">
          <div>
            <h2 class="text-base font-semibold text-zinc-100">Лінійний нейрон: додавання та віднімання</h2>
            <p class="text-xs text-zinc-400">
              Без функції активації (<span class="font-mono text-zinc-200">f(z) = z</span>) нейрон обчислює лінійну комбінацію
            </p>
          </div>
          <UiBadge variant="secondary">2 → 1 (Лінійна)</UiBadge>
        </div>

        <!-- Presets -->
        <div class="space-y-2">
          <div class="text-xs font-medium text-zinc-400">Готові операції:</div>
          <div class="flex flex-wrap gap-2">
            <UiButton
              size="sm"
              :variant="w1 === 1 && w2 === 1 && bias === 0 ? 'default' : 'secondary'"
              @click="setPreset(1, 1, 0)"
            >
              Додавання (x₁ + x₂)
            </UiButton>
            <UiButton
              size="sm"
              :variant="w1 === 1 && w2 === -1 && bias === 0 ? 'default' : 'secondary'"
              @click="setPreset(1, -1, 0)"
            >
              Віднімання (x₁ − x₂)
            </UiButton>
            <UiButton
              size="sm"
              :variant="w1 === 2 && w2 === -0.5 && bias === 1 ? 'default' : 'secondary'"
              @click="setPreset(2, -0.5, 1)"
            >
              Комбінація (2x₁ − 0.5x₂ + 1)
            </UiButton>
          </div>
        </div>

        <!-- Inputs -->
        <div class="grid grid-cols-1 gap-4 sm:grid-cols-2 rounded-lg border border-zinc-800 bg-zinc-950/70 p-3.5">
          <UiSlider
            v-model="x1"
            :min="-10"
            :max="10"
            :step="0.5"
            label="Вхід x₁"
            :value-display="x1.toFixed(1)"
          />
          <UiSlider
            v-model="x2"
            :min="-10"
            :max="10"
            :step="0.5"
            label="Вхід x₂"
            :value-display="x2.toFixed(1)"
          />
        </div>

        <!-- Weights & Bias -->
        <div class="space-y-3 rounded-lg border border-zinc-800 bg-zinc-950/70 p-3.5">
          <div class="text-xs font-semibold uppercase tracking-wider text-zinc-400">Параметри (Ваги та зсув)</div>
          <UiSlider
            v-model="w1"
            :min="-3"
            :max="3"
            :step="0.1"
            label="Вага w₁"
            :value-display="w1.toFixed(2)"
          />
          <UiSlider
            v-model="w2"
            :min="-3"
            :max="3"
            :step="0.1"
            label="Вага w₂"
            :value-display="w2.toFixed(2)"
          />
          <UiSlider
            v-model="bias"
            :min="-5"
            :max="5"
            :step="0.5"
            label="Зсув b (bias)"
            :value-display="bias.toFixed(2)"
          />
        </div>
      </UiCard>

      <!-- Live Formula & Calculus Insight -->
      <UiCard class="p-5 lg:col-span-7 flex flex-col justify-between gap-4">
        <div class="space-y-4">
          <div class="flex items-center justify-between">
            <h3 class="text-base font-semibold text-zinc-100">Математичний запис нейрона</h3>
            <div class="rounded-lg border border-emerald-500/30 bg-emerald-500/10 px-3 py-1.5 font-mono text-sm font-bold text-emerald-300">
              Вихід y = {{ outputVal.toFixed(2) }}
            </div>
          </div>

          <div class="rounded-xl border border-zinc-800 bg-zinc-950 p-4 text-center">
            <MathFormula tex="y = w_1 x_1 + w_2 x_2 + b" :display-mode="true" class="text-zinc-300" />
            <div class="mt-2 border-t border-zinc-800 pt-2">
              <MathFormula :tex="formulaTex" :display-mode="true" class="text-emerald-300" />
            </div>
          </div>

          <div class="grid grid-cols-1 gap-3 sm:grid-cols-2 text-xs">
            <div class="rounded-lg border border-zinc-800 bg-zinc-900/50 p-3 space-y-1">
              <div class="font-semibold text-zinc-200">Як інтерпретувати ваги?</div>
              <p class="text-zinc-400 leading-relaxed">
                Частинні похідні виходу по входах:
                <MathFormula tex="\frac{\partial y}{\partial x_1} = w_1" />,
                <MathFormula tex="\frac{\partial y}{\partial x_2} = w_2" />.
                Кожна вага — це чутливість виходу до зміни відповідного входу:
                додатна вага підсилює сигнал (зелена лінія), від'ємна — інвертує (червона лінія).
              </p>
            </div>
            <div class="rounded-lg border border-amber-500/25 bg-amber-500/5 p-3 space-y-1">
              <div class="font-semibold text-amber-300">Обмеження лінійності</div>
              <p class="text-zinc-300 leading-relaxed">
                Композиція будь-яких лінійних шарів <MathFormula tex="W_2(W_1 x + b_1) + b_2" /> завжди залишається лінійною функцією.
                Така мережа легко додає і віднімає, але <strong>не здатна</strong> перемножити <MathFormula tex="x_1 \cdot x_2" /> без нелінійної функції активації (як-от сигмоїда)!
              </p>
            </div>
          </div>
        </div>
      </UiCard>
    </div>

    <!-- Shared NeuralNetworkViz component -->
    <UiCard class="p-4">
      <div class="mb-2">
        <h3 class="text-base font-semibold text-zinc-100">Той самий компонент візуалізації моделі</h3>
        <p class="text-xs text-zinc-400">
          Спробуйте покрутити ваги <span class="font-mono">w₁</span> та <span class="font-mono">w₂</span>, щоб побачити перехід кольору ребер від червоного через чорний до зеленого
        </p>
      </div>
      <NeuralNetworkViz
        :layer-names="['Вхідний шар', 'Вихідний нейрон']"
        :activations="forwardResult.activations"
        :weights="[layers[0].weights]"
        :biases="[layers[0].biases]"
        :node-labels="[['x₁', 'x₂'], ['y']]"
        :activation-ranges="[[-10, 10], [-15, 15]]"
        :max-weight-scale="3"
        :show-numeric-values="true"
        :editable="true"
        :weight-range="[-3, 3]"
        :bias-range="[-5, 5]"
        :edit-step="0.1"
        :height="280"
        @update-weight="onUpdateWeight"
        @update-bias="onUpdateBias"
      />
    </UiCard>
  </div>
</template>
