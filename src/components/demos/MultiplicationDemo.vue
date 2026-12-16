<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'
import { Pause, Play, RotateCcw, Sparkles } from 'lucide-vue-next'
import mulWeightsData from '@/data/mul-weights.json'
import { forwardPass, trainStep, type ActivationType, type LayerParams } from '@/lib/nn'
import NeuralNetworkViz, { type BiasUpdatePayload, type WeightUpdatePayload } from '@/components/NeuralNetworkViz.vue'
import UiCard from '@/components/ui/UiCard.vue'
import UiButton from '@/components/ui/UiButton.vue'
import UiSlider from '@/components/ui/UiSlider.vue'
import UiBadge from '@/components/ui/UiBadge.vue'
import MathFormula from '@/components/ui/MathFormula.vue'

interface MulWeightsJson {
  architecture: number[]
  activations: string[]
  testMse: number
  layers: Array<{ weights: number[][]; biases: number[]; activation: ActivationType }>
}

const pretrained = mulWeightsData as MulWeightsJson

const x1 = ref(1.5)
const x2 = ref(-1.5)
const hiddenActivation = ref<ActivationType>('sigmoid')
const showHiddenWeights = ref(false)

// Reactive editable layer parameters (2 -> 4 -> 1)
const w1 = ref<number[][]>(pretrained.layers[0].weights.map((r) => [...r]))
const b1 = ref<number[]>([...pretrained.layers[0].biases])
const w2 = ref<number[][]>(pretrained.layers[1].weights.map((r) => [...r]))
const b2 = ref<number[]>([...pretrained.layers[1].biases])

const layers = computed<LayerParams[]>(() => [
  { weights: w1.value, biases: b1.value, activation: hiddenActivation.value },
  { weights: w2.value, biases: b2.value, activation: 'linear' },
])

const forwardResult = computed(() => forwardPass([x1.value, x2.value], layers.value))
const predicted = computed(() => forwardResult.value.activations[2]?.[0] ?? 0)
const exactProduct = computed(() => x1.value * x2.value)
const absError = computed(() => Math.abs(predicted.value - exactProduct.value))

// Training dataset on [-2, 2]^2 for live browser backpropagation
const trainDataset = (() => {
  const pts: Array<{ x: number[]; y: number[] }> = []
  for (let i = -4; i <= 4; i++) {
    for (let j = -4; j <= 4; j++) {
      const a = i * 0.5
      const b = j * 0.5
      pts.push({ x: [a, b], y: [a * b] })
    }
  }
  return pts
})()

const isTraining = ref(false)
const trainEpochs = ref(0)
const lossHistory = ref<number[]>([])
let trainTimer: number | null = null

function computeCurrentMse(): number {
  let sum = 0
  for (const pt of trainDataset) {
    const out = forwardPass(pt.x, layers.value).activations[2][0]
    sum += (out - pt.y[0]) ** 2
  }
  return sum / trainDataset.length
}

function loadPretrained() {
  stopTraining()
  hiddenActivation.value = 'sigmoid'
  w1.value = pretrained.layers[0].weights.map((r) => [...r])
  b1.value = [...pretrained.layers[0].biases]
  w2.value = pretrained.layers[1].weights.map((r) => [...r])
  b2.value = [...pretrained.layers[1].biases]
  trainEpochs.value = 0
  lossHistory.value = [computeCurrentMse()]
}

function randomizeWeights() {
  stopTraining()
  w1.value = Array.from({ length: 4 }, () => [
    Number(((Math.random() - 0.5) * 1.6).toFixed(2)),
    Number(((Math.random() - 0.5) * 1.6).toFixed(2)),
  ])
  b1.value = Array.from({ length: 4 }, () => Number(((Math.random() - 0.5) * 1.0).toFixed(2)))
  w2.value = [Array.from({ length: 4 }, () => Number(((Math.random() - 0.5) * 2.0).toFixed(2)))]
  b2.value = [0]
  trainEpochs.value = 0
  lossHistory.value = [computeCurrentMse()]
}

function toggleTrainInBrowser() {
  if (isTraining.value) {
    stopTraining()
    return
  }
  isTraining.value = true
  const lr = hiddenActivation.value === 'sigmoid' ? 0.08 : 0.004
  trainTimer = window.setInterval(() => {
    const working: LayerParams[] = [
      { weights: w1.value.map((r) => [...r]), biases: [...b1.value], activation: hiddenActivation.value },
      { weights: w2.value.map((r) => [...r]), biases: [...b2.value], activation: 'linear' },
    ]
    let lastLoss = 0
    for (let k = 0; k < 25; k++) {
      lastLoss = trainStep(trainDataset, working, lr).loss
      trainEpochs.value += 1
    }
    w1.value = working[0].weights
    b1.value = working[0].biases
    w2.value = working[1].weights
    b2.value = working[1].biases
    lossHistory.value = [...lossHistory.value.slice(-79), lastLoss]
  }, 60)
}

function stopTraining() {
  isTraining.value = false
  if (trainTimer !== null) {
    clearInterval(trainTimer)
    trainTimer = null
  }
}

function onUpdateWeight(payload: WeightUpdatePayload) {
  stopTraining()
  if (payload.layerIdx === 0 && w1.value[payload.toIdx]) {
    w1.value[payload.toIdx][payload.fromIdx] = payload.value
  } else if (payload.layerIdx === 1 && w2.value[payload.toIdx]) {
    w2.value[payload.toIdx][payload.fromIdx] = payload.value
  }
  trainEpochs.value = 0
  lossHistory.value = [computeCurrentMse()]
}

function onUpdateBias(payload: BiasUpdatePayload) {
  stopTraining()
  if (payload.layerIdx === 0 && payload.nodeIdx < b1.value.length) {
    b1.value[payload.nodeIdx] = payload.value
  } else if (payload.layerIdx === 1 && payload.nodeIdx < b2.value.length) {
    b2.value[payload.nodeIdx] = payload.value
  }
  trainEpochs.value = 0
  lossHistory.value = [computeCurrentMse()]
}

// 2D comparison heatmaps: true x1*x2 vs model prediction
const trueCanvasRef = ref<HTMLCanvasElement | null>(null)
const predCanvasRef = ref<HTMLCanvasElement | null>(null)

function valueToHeatRgb(v: number): [number, number, number] {
  // v in [-4, 4]: negative -> red, 0 -> dark, positive -> green
  const t = Math.min(1, Math.abs(v) / 4)
  if (v > 0) return [Math.round(25 * t), Math.round(200 * t), Math.round(90 * t)]
  if (v < 0) return [Math.round(230 * t), Math.round(60 * t), Math.round(60 * t)]
  return [10, 10, 12]
}

function renderHeatmaps() {
  const cTrue = trueCanvasRef.value
  const cPred = predCanvasRef.value
  if (!cTrue || !cPred) return
  const ctxT = cTrue.getContext('2d')!
  const ctxP = cPred.getContext('2d')!
  const S = cTrue.width
  const imgT = ctxT.createImageData(S, S)
  const imgP = ctxP.createImageData(S, S)

  const currentLayers = layers.value
  for (let py = 0; py < S; py++) {
    const xv2 = 2 - (py / (S - 1)) * 4
    for (let px = 0; px < S; px++) {
      const xv1 = -2 + (px / (S - 1)) * 4
      const [rt, gt, bt] = valueToHeatRgb(xv1 * xv2)
      const predVal = forwardPass([xv1, xv2], currentLayers).activations[2][0]
      const [rp, gp, bp] = valueToHeatRgb(predVal)

      const idx = (py * S + px) * 4
      imgT.data[idx] = rt
      imgT.data[idx + 1] = gt
      imgT.data[idx + 2] = bt
      imgT.data[idx + 3] = 255

      imgP.data[idx] = rp
      imgP.data[idx + 1] = gp
      imgP.data[idx + 2] = bp
      imgP.data[idx + 3] = 255
    }
  }
  ctxT.putImageData(imgT, 0, 0)
  ctxP.putImageData(imgP, 0, 0)
}

watch(hiddenActivation, () => {
  stopTraining()
  trainEpochs.value = 0
  lossHistory.value = [computeCurrentMse()]
})

watch([w1, b1, w2, b2, hiddenActivation], renderHeatmaps, { deep: true, flush: 'post' })
onMounted(() => {
  lossHistory.value = [computeCurrentMse()]
  renderHeatmaps()
})
onUnmounted(stopTraining)

const lossSvgPath = computed(() => {
  const finite = lossHistory.value.filter((v) => Number.isFinite(v))
  if (finite.length < 2) return ''
  const maxL = Math.max(2.0, ...finite)
  return finite
    .map((val, idx) => {
      const x = (idx / (finite.length - 1)) * 280
      const y = 76 - Math.min(1, Math.max(0, val / maxL)) * 68
      return `${idx === 0 ? 'M' : 'L'} ${x.toFixed(1)} ${y.toFixed(1)}`
    })
    .join(' ')
})
</script>

<template>
  <div class="space-y-5">
    <!-- Top Controls & Comparison -->
    <div class="grid grid-cols-1 gap-4 lg:grid-cols-12">
      <!-- Left: Inputs, Activation Mode & Training Controls -->
      <UiCard class="p-5 lg:col-span-5 space-y-4">
        <div class="flex flex-wrap items-start justify-between gap-2">
          <div>
            <h2 class="text-base font-semibold text-zinc-100">Мережа для множення: x₁ · x₂</h2>
            <p class="text-xs text-zinc-400">
              Перемкніть активацію прихованого шару, щоб побачити, чому без <MathFormula tex="\sigma(z)" /> множення неможливе
            </p>
          </div>
          <UiBadge variant="secondary">2 → 4 → 1</UiBadge>
        </div>

        <!-- Activation Selector -->
        <div class="space-y-1.5">
          <div class="text-xs font-medium text-zinc-400">Функція активації прихованого шару:</div>
          <div class="grid grid-cols-2 gap-2">
            <UiButton
              size="sm"
              :variant="hiddenActivation === 'linear' ? 'default' : 'secondary'"
              @click="hiddenActivation = 'linear'"
            >
              Без сигмоїди (Лінійна)
            </UiButton>
            <UiButton
              size="sm"
              :variant="hiddenActivation === 'sigmoid' ? 'default' : 'secondary'"
              @click="hiddenActivation = 'sigmoid'"
            >
              Із сигмоїдою σ(z)
            </UiButton>
          </div>
        </div>

        <!-- Input Sliders -->
        <div class="grid grid-cols-2 gap-4 rounded-lg border border-zinc-800 bg-zinc-950/70 p-3.5">
          <UiSlider v-model="x1" :min="-2" :max="2" :step="0.1" label="Вхід x₁" :value-display="x1.toFixed(1)" />
          <UiSlider v-model="x2" :min="-2" :max="2" :step="0.1" label="Вхід x₂" :value-display="x2.toFixed(1)" />
        </div>

        <!-- Training & Preset Buttons -->
        <div class="flex flex-wrap gap-2">
          <UiButton size="sm" variant="secondary" @click="loadPretrained">
            <Sparkles class="h-3.5 w-3.5" />
            Навчені ваги (Sigmoid)
          </UiButton>
          <UiButton size="sm" variant="outline" @click="randomizeWeights">
            <RotateCcw class="h-3.5 w-3.5" />
            Випадкові ваги
          </UiButton>
          <UiButton size="sm" @click="toggleTrainInBrowser">
            <component :is="isTraining ? Pause : Play" class="h-3.5 w-3.5" />
            {{ isTraining ? 'Зупинити навчання' : 'Навчити в браузері' }}
          </UiButton>
        </div>

        <!-- Live MSE Curve -->
        <div class="rounded-lg border border-zinc-800 bg-zinc-950 p-3 space-y-1.5">
          <div class="flex items-center justify-between text-xs">
            <span class="text-zinc-400">Середня похибка (MSE) по сітці [-2, 2]²:</span>
            <span class="font-mono font-bold text-emerald-400">
              {{ (lossHistory[lossHistory.length - 1] ?? 0).toFixed(4) }}
              <span class="text-zinc-500 font-normal">({{ trainEpochs }} епох)</span>
            </span>
          </div>
          <svg viewBox="0 0 280 80" class="w-full h-16 rounded bg-[#050608]">
            <path v-if="lossSvgPath" :d="lossSvgPath" fill="none" stroke="#22c55e" stroke-width="2" />
          </svg>
        </div>
      </UiCard>

      <!-- Right: Predictions + 2D Surface Comparison + Editable Weights -->
      <UiCard class="p-5 lg:col-span-7 space-y-4">
        <!-- Output comparison metrics -->
        <div class="grid grid-cols-3 gap-3 text-center">
          <div class="rounded-xl border border-zinc-800 bg-zinc-950 p-3">
            <div class="text-[11px] text-zinc-400">Прогноз мережі ŷ</div>
            <div class="font-mono text-2xl font-bold text-emerald-400">{{ predicted.toFixed(3) }}</div>
          </div>
          <div class="rounded-xl border border-zinc-800 bg-zinc-950 p-3">
            <div class="text-[11px] text-zinc-400">Точний добуток x₁·x₂</div>
            <div class="font-mono text-2xl font-bold text-zinc-100">{{ exactProduct.toFixed(3) }}</div>
          </div>
          <div class="rounded-xl border border-zinc-800 bg-zinc-950 p-3">
            <div class="text-[11px] text-zinc-400">Абсолютна похибка</div>
            <div
              class="font-mono text-2xl font-bold"
              :class="absError < 0.08 ? 'text-emerald-400' : 'text-amber-400'"
            >
              {{ absError.toFixed(3) }}
            </div>
          </div>
        </div>

        <!-- 2D surface heatmaps -->
        <div class="grid grid-cols-1 gap-4 sm:grid-cols-12 items-center">
          <div class="sm:col-span-6 flex items-center justify-around rounded-xl border border-zinc-800 bg-zinc-950 p-3">
            <div class="text-center space-y-1">
              <div class="text-[11px] font-medium text-zinc-300">Еталон x₁·x₂</div>
              <canvas ref="trueCanvasRef" width="84" height="84" class="h-24 w-24 rounded border border-zinc-700" />
            </div>
            <div class="text-center space-y-1">
              <div class="text-[11px] font-medium text-zinc-300">
                Мережа ({{ hiddenActivation === 'sigmoid' ? 'Sigmoid' : 'Лінійна' }})
              </div>
              <canvas ref="predCanvasRef" width="84" height="84" class="h-24 w-24 rounded border border-zinc-700" />
            </div>
          </div>

          <div class="sm:col-span-6 rounded-xl border border-zinc-800 bg-zinc-900/50 p-3.5 text-xs text-zinc-300 space-y-1.5">
            <div class="font-semibold text-zinc-100">Чому так відбувається?</div>
            <p class="text-zinc-400 leading-relaxed">
              Поверхня <MathFormula tex="z = x_1 \cdot x_2" /> — це гіперболічний параболоїд («сідло»).
              Без сигмоїди мережа може побудувати лише <strong>площину</strong>, тому при навчанні вона завжди застрягає на великій похибці.
              Із сигмоїдою <MathFormula tex="4" /> нейрони формують вигнуту нелінійну поверхню з точністю MSE ≈ 0.0005.
            </p>
          </div>
        </div>

        <!-- Editable Output & Hidden Weights -->
        <div class="rounded-xl border border-zinc-800 bg-zinc-950/70 p-3.5 space-y-2.5">
          <div class="flex flex-wrap items-center justify-between gap-2 text-xs">
            <span class="font-semibold text-zinc-300">Редагування ваг моделі</span>
            <button
              type="button"
              class="text-emerald-400 hover:text-emerald-300 underline underline-offset-2 cursor-pointer"
              @click="showHiddenWeights = !showHiddenWeights"
            >
              {{ showHiddenWeights ? 'Сховати ваги прихованого шару' : 'Показати ваги прихованого шару (w₁, b₁)' }}
            </button>
          </div>
          <div class="grid grid-cols-2 gap-3 sm:grid-cols-5">
            <UiSlider
              v-for="idx in 4"
              :key="`w2-${idx}`"
              v-model="w2[0][idx - 1]"
              :min="-10"
              :max="10"
              :step="0.1"
              :label="`w₂,${idx}`"
              :value-display="w2[0][idx - 1].toFixed(2)"
            />
            <UiSlider
              v-model="b2[0]"
              :min="-5"
              :max="5"
              :step="0.1"
              label="b_out"
              :value-display="b2[0].toFixed(2)"
            />
          </div>

          <div v-if="showHiddenWeights" class="pt-2.5 mt-2.5 border-t border-zinc-800 grid grid-cols-2 gap-3 sm:grid-cols-4">
            <div v-for="j in 4" :key="`h-${j}`" class="space-y-2 rounded-lg border border-zinc-800/80 bg-zinc-900/40 p-2">
              <div class="text-[11px] font-semibold text-zinc-400">Нейрон #{{ j }}</div>
              <UiSlider v-model="w1[j - 1][0]" :min="-3" :max="3" :step="0.05" :label="`w₁,${j}(x₁)`" :value-display="w1[j - 1][0].toFixed(2)" />
              <UiSlider v-model="w1[j - 1][1]" :min="-3" :max="3" :step="0.05" :label="`w₁,${j}(x₂)`" :value-display="w1[j - 1][1].toFixed(2)" />
              <UiSlider v-model="b1[j - 1]" :min="-3" :max="3" :step="0.05" :label="`b₁,${j}`" :value-display="b1[j - 1].toFixed(2)" />
            </div>
          </div>
        </div>
      </UiCard>
    </div>

    <!-- Shared NeuralNetworkViz component -->
    <UiCard class="p-4">
      <div class="mb-2 flex items-center justify-between">
        <div>
          <h3 class="text-base font-semibold text-zinc-100">Архітектура мережі множення (2 → 4 → 1)</h3>
          <p class="text-xs text-zinc-400">
            Використано той самий компонент візуалізації: 4 приховані нейрони поєднують <MathFormula tex="x_1 \pm x_2" /> через сигмоїду
          </p>
        </div>
      </div>

      <NeuralNetworkViz
        :layer-names="['Вхідний шар', `Прихований шар (${hiddenActivation === 'sigmoid' ? 'Sigmoid' : 'Лінійний'})`, 'Вихідний нейрон']"
        :activations="forwardResult.activations"
        :weights="[w1, w2]"
        :biases="[b1, b2]"
        :node-labels="[['x₁', 'x₂'], undefined, ['ŷ']]"
        :activation-ranges="[[-2, 2], hiddenActivation === 'sigmoid' ? [0, 1] : [-3, 3], [-4, 4]]"
        :max-weight-scale="4"
        :show-numeric-values="true"
        :editable="true"
        :weight-range="[-10, 10]"
        :bias-range="[-5, 5]"
        :edit-step="0.1"
        :height="340"
        @update-weight="onUpdateWeight"
        @update-bias="onUpdateBias"
      />
    </UiCard>
  </div>
</template>
