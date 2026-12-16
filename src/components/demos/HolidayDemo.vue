<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { RotateCcw, Sparkles, Trash2 } from 'lucide-vue-next'
import { forwardPass, type LayerParams } from '@/lib/nn'
import ConfettiOverlay from '@/components/ConfettiOverlay.vue'
import NeuralNetworkViz, { type BiasUpdatePayload, type WeightUpdatePayload } from '@/components/NeuralNetworkViz.vue'
import UiCard from '@/components/ui/UiCard.vue'
import UiButton from '@/components/ui/UiButton.vue'
import UiBadge from '@/components/ui/UiBadge.vue'
import MathFormula from '@/components/ui/MathFormula.vue'

const TARGET = 'матаналіз'
const targetChars = Array.from(TARGET)

const wordInput = ref('інтеграли')
const weights = ref<number[]>([10, 10, 10, 10, 10, 10, 10, 10, 10])
const bias = ref<number>(-85)

const chars = computed(() => {
  const arr = Array.from(wordInput.value.toLowerCase())
  return targetChars.map((_, idx) => arr[idx] ?? '')
})

const inputActivations = computed(() =>
  targetChars.map((expected, idx) => (chars.value[idx] === expected ? 1 : 0))
)

const matchedCount = computed(() =>
  inputActivations.value.reduce((acc: number, v: number) => acc + v, 0)
)

const layers = computed<LayerParams[]>(() => [
  {
    weights: [weights.value],
    biases: [bias.value],
    activation: 'sigmoid',
  },
])

const forwardResult = computed(() => forwardPass(inputActivations.value, layers.value))
const zVal = computed(() => forwardResult.value.preActivations[0]?.[0] ?? 0)
const sigmoidOut = computed(() => forwardResult.value.activations[1]?.[0] ?? 0)
const binaryOutput = computed(() => (sigmoidOut.value >= 0.5 ? 1 : 0))
const isHoliday = computed(() => binaryOutput.value === 1)
const confettiTrigger = ref(0)

watch(isHoliday, (now, prev) => {
  if (now && !prev) {
    confettiTrigger.value += 1
  }
})

const inputNodeLabels = computed(() =>
  targetChars.map((_, idx) => {
    const ch = chars.value[idx] || '_'
    return `${idx + 1}: ${ch}`
  })
)

function setWord(val: string) {
  wordInput.value = val
}

function resetModelParams() {
  weights.value = [10, 10, 10, 10, 10, 10, 10, 10, 10]
  bias.value = -85
}

function onUpdateWeight(payload: WeightUpdatePayload) {
  if (payload.layerIdx === 0 && payload.toIdx === 0 && payload.fromIdx >= 0 && payload.fromIdx < 9) {
    const next = [...weights.value]
    next[payload.fromIdx] = payload.value
    weights.value = next
  }
}

function onUpdateBias(payload: BiasUpdatePayload) {
  if (payload.layerIdx === 0 && payload.nodeIdx === 0) {
    bias.value = payload.value
  }
}

const formulaTex = computed(() => {
  const terms = inputActivations.value
    .map((x, i) => `${weights.value[i].toFixed(0)}\\cdot${x}`)
    .join(' + ')
  const bStr = bias.value >= 0 ? `+ ${bias.value.toFixed(0)}` : `- ${Math.abs(bias.value).toFixed(0)}`
  return `z = ${terms} ${bStr} = ${zVal.value.toFixed(1)}, \\quad \\hat{y} = \\sigma(${zVal.value.toFixed(1)}) = ${sigmoidOut.value.toFixed(4)}`
})
</script>

<template>
  <div class="space-y-5">
    <ConfettiOverlay :trigger="confettiTrigger" />
    <div class="grid grid-cols-1 gap-4 lg:grid-cols-12">
      <!-- Left: 9-letter input & letter slot visualizers -->
      <UiCard class="p-5 lg:col-span-6 space-y-4">
        <div class="flex flex-wrap items-start justify-between gap-2">
          <div>
            <h2 class="text-base font-semibold text-zinc-100">Вхід із 9 літер: детектор свята</h2>
            <p class="text-xs text-zinc-400">
              Кожен з 9 вхідних нейронів дорівнює <span class="font-mono text-zinc-200">1</span>, якщо відповідна літера збігається зі словом <span class="font-semibold text-emerald-400">«матаналіз»</span>
            </p>
          </div>
          <UiBadge variant="secondary">9 → 1 (Sigmoid)</UiBadge>
        </div>

        <!-- Text input -->
        <div class="space-y-2">
          <div class="flex items-center justify-between text-xs">
            <label for="holiday-word-input" class="font-medium text-zinc-300">
              Введіть слово (9 літер):
            </label>
            <span class="font-mono text-zinc-400">
              Збігів: <strong class="text-zinc-100">{{ matchedCount }} / 9</strong>
            </span>
          </div>
          <input
            id="holiday-word-input"
            v-model="wordInput"
            type="text"
            maxlength="9"
            placeholder="Введіть 9 літер..."
            class="w-full rounded-xl border border-zinc-700 bg-zinc-950 px-4 py-2.5 font-mono text-lg tracking-widest text-zinc-100 placeholder:text-zinc-600 focus:border-emerald-500 focus:outline-none"
          />
        </div>

        <!-- 9 visual letter slots -->
        <div class="grid grid-cols-9 gap-1.5">
          <div
            v-for="(expected, idx) in targetChars"
            :key="idx"
            class="flex flex-col items-center rounded-lg border p-2 text-center transition-colors"
            :class="
              inputActivations[idx] === 1
                ? 'border-emerald-500/60 bg-emerald-500/15'
                : 'border-red-500/35 bg-zinc-950'
            "
          >
            <span class="text-[10px] font-mono text-zinc-500">{{ idx + 1 }}</span>
            <span
              class="font-mono text-base font-bold uppercase"
              :class="inputActivations[idx] === 1 ? 'text-emerald-300' : 'text-zinc-300'"
            >
              {{ chars[idx] || '·' }}
            </span>
            <span class="text-[10px] font-mono text-zinc-500">({{ expected }})</span>
          </div>
        </div>

        <!-- Quick preset buttons -->
        <div class="flex flex-wrap gap-2 pt-1">
          <UiButton
            size="sm"
            :variant="wordInput.toLowerCase() === 'матаналіз' ? 'default' : 'secondary'"
            @click="setWord('матаналіз')"
          >
            <Sparkles class="h-3.5 w-3.5" />
            матаналіз
          </UiButton>
          <UiButton
            size="sm"
            variant="secondary"
            @click="setWord('матанєліз')"
          >
            матанєліз (1 помилка)
          </UiButton>
          <UiButton
            size="sm"
            variant="secondary"
            @click="setWord('інтеграли')"
          >
            інтеграли
          </UiButton>
          <UiButton size="sm" variant="outline" @click="setWord('')">
            <Trash2 class="h-3.5 w-3.5" />
            Очистити
          </UiButton>
          <UiButton size="sm" variant="outline" @click="resetModelParams">
            <RotateCcw class="h-3.5 w-3.5" />
            Скинути ваги
          </UiButton>
        </div>
      </UiCard>

      <!-- Right: Holiday / Not Holiday Celebration Output & Formula -->
      <UiCard
        class="p-5 lg:col-span-6 flex flex-col justify-between gap-4 transition-colors"
        :class="isHoliday ? 'border-emerald-500/50 bg-emerald-950/15' : 'border-zinc-800'"
      >
        <div class="flex flex-col sm:flex-row items-center justify-between gap-4 rounded-xl border border-zinc-800/90 bg-zinc-950/80 p-5">
          <div class="flex items-center gap-4">
            <div
              class="flex h-20 w-20 items-center justify-center rounded-2xl border text-5xl transition-transform duration-200"
              :class="
                isHoliday
                  ? 'border-emerald-500/50 bg-emerald-500/15 scale-105'
                  : 'border-red-500/30 bg-red-500/10'
              "
              aria-label="Статус свята"
            >
              {{ isHoliday ? '❤️' : '💔' }}
            </div>
            <div>
              <div class="text-xs uppercase tracking-wider text-zinc-400">Вердикт нейронної мережі</div>
              <div
                class="text-3xl font-bold tracking-tight"
                :class="isHoliday ? 'text-emerald-400' : 'text-red-400'"
              >
                {{ isHoliday ? 'Свято!' : 'Не свято' }}
              </div>
              <div class="mt-0.5 text-xs text-zinc-400">
                {{
                  isHoliday
                    ? 'Усі умови виконано — можна святкувати матаналіз!'
                    : 'Ще не «матаналіз» — поріг активації не подолано.'
                }}
              </div>
            </div>
          </div>

          <div class="flex flex-col items-center rounded-xl border border-zinc-800 bg-zinc-900/70 px-5 py-3">
            <span class="text-[10px] uppercase tracking-wider text-zinc-400">Вихід (0 або 1)</span>
            <span
              class="font-mono text-4xl font-extrabold"
              :class="isHoliday ? 'text-emerald-400' : 'text-red-400'"
            >
              {{ binaryOutput }}
            </span>
            <span class="font-mono text-[11px] text-zinc-400">σ(z) = {{ sigmoidOut.toFixed(4) }}</span>
          </div>
        </div>

        <div class="rounded-xl border border-zinc-800 bg-zinc-950 p-3.5 text-xs space-y-2">
          <div class="flex items-center justify-between text-zinc-400">
            <span>Логіка «І» на одному сигмоїдному нейроні (аналог AND-вентиля):</span>
            <span class="font-mono text-zinc-300">поріг b = {{ bias.toFixed(0) }}</span>
          </div>
          <MathFormula :tex="formulaTex" :display-mode="true" class="text-zinc-200" />
          <p class="text-zinc-400 leading-relaxed">
            Коли збігаються всі 9 літер, сума <MathFormula tex="9 \cdot 10 = 90 > 85" />, тому <MathFormula tex="z = +5" /> і <MathFormula tex="\sigma(5) \approx 0.993 \to 1" />.
            Варто помилитися бодай в одній літері — і <MathFormula tex="z \le -5" />, отже <MathFormula tex="\sigma(z) \le 0.007 \to 0" />.
          </p>
        </div>
      </UiCard>
    </div>

    <!-- Bottom: Shared NeuralNetworkViz 9 -> 1 -->
    <UiCard class="p-4">
      <div class="mb-2 flex flex-wrap items-center justify-between gap-2">
        <div>
          <h3 class="text-base font-semibold text-zinc-100">Візуалізація нейронної мережі (9 → 1)</h3>
          <p class="text-xs text-zinc-400">
            Клікніть, потягніть або прокрутіть колесом будь-яку вагу чи зміщення <span class="font-mono">b</span> прямо на графі
          </p>
        </div>
      </div>

      <NeuralNetworkViz
        :layer-names="['9 літер входу (збіг = 1)', 'Нейрон «Свято» (Sigmoid)']"
        :activations="forwardResult.activations"
        :weights="[layers[0].weights]"
        :biases="[layers[0].biases]"
        :node-labels="[inputNodeLabels, [isHoliday ? '1 ❤️' : '0 💔']]"
        :activation-ranges="[[0, 1], [0, 1]]"
        :max-weight-scale="10"
        :show-numeric-values="true"
        :editable="true"
        :celebrate="isHoliday"
        :weight-range="[-12, 12]"
        :bias-range="[-95, 10]"
        :edit-step="1"
        :height="460"
        @update-weight="onUpdateWeight"
        @update-bias="onUpdateBias"
      />
    </UiCard>
  </div>
</template>
