<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import mnistWeightsData from '@/data/mnist-weights.json'
import mnistSamplesData from '@/data/mnist-samples.json'
import { forwardPass, type LayerParams } from '@/lib/nn'
import { preprocessCanvasToMnist } from '@/lib/mnistPreprocess'
import DrawingCanvas from '@/components/DrawingCanvas.vue'
import NeuralNetworkViz, { type NodeSelectPayload } from '@/components/NeuralNetworkViz.vue'
import UiCard from '@/components/ui/UiCard.vue'
import UiButton from '@/components/ui/UiButton.vue'
import UiBadge from '@/components/ui/UiBadge.vue'
import MathFormula from '@/components/ui/MathFormula.vue'

interface MnistWeightsJson {
  architecture: number[]
  activation: string
  testAccuracy: number
  layers: Array<{ weights: number[][]; biases: number[] }>
}

interface MnistSample {
  digit: number
  pixels: number[]
}

const modelData = mnistWeightsData as MnistWeightsJson
const samples = mnistSamplesData as MnistSample[]

const layers: LayerParams[] = modelData.layers.map((l) => ({
  weights: l.weights,
  biases: l.biases,
  activation: 'sigmoid',
}))

const weightMatrices = layers.map((l) => l.weights)
const biasVectors = layers.map((l) => l.biases)

const drawingRef = ref<InstanceType<typeof DrawingCanvas> | null>(null)
const previewCanvasRef = ref<HTMLCanvasElement | null>(null)
const receptiveCanvasRef = ref<HTMLCanvasElement | null>(null)

const inputPixels = ref<number[]>(new Array(784).fill(0))
const hoveredNeuron = ref<NodeSelectPayload | null>(null)
const selectedHidden1Idx = ref<number>(0)

const forwardResult = computed(() => forwardPass(inputPixels.value, layers))
const outputActivations = computed(() => forwardResult.value.activations[3] ?? new Array(10).fill(0))

const hasInk = computed(() => inputPixels.value.some((v) => v > 0.05))

const prediction = computed(() => {
  const out = outputActivations.value
  let bestIdx = 0
  for (let i = 1; i < out.length; i++) {
    if (out[i] > out[bestIdx]) bestIdx = i
  }
  return {
    digit: bestIdx,
    confidence: out[bestIdx] ?? 0,
  }
})

function draw28x28Preview(pixels: number[]) {
  const canvas = previewCanvasRef.value
  if (!canvas) return
  const ctx = canvas.getContext('2d')!
  const img = ctx.createImageData(28, 28)
  for (let i = 0; i < 784; i++) {
    const v = Math.round(Math.max(0, Math.min(1, pixels[i] ?? 0)) * 255)
    img.data[i * 4] = v
    img.data[i * 4 + 1] = v
    img.data[i * 4 + 2] = v
    img.data[i * 4 + 3] = 255
  }
  ctx.putImageData(img, 0, 0)
}

function drawReceptiveField(neuronIdx: number) {
  const canvas = receptiveCanvasRef.value
  if (!canvas) return
  const ctx = canvas.getContext('2d')!
  const weights = layers[0].weights[neuronIdx]
  if (!weights) return

  const img = ctx.createImageData(28, 28)
  const maxAbs = 0.6
  for (let i = 0; i < 784; i++) {
    const w = weights[i] ?? 0
    const t = Math.min(1, Math.abs(w) / maxAbs)
    let r = 0
    let g = 0
    let b = 0
    if (w > 0) {
      r = Math.round(34 * t)
      g = Math.round(211 * t)
      b = Math.round(94 * t)
    } else if (w < 0) {
      r = Math.round(239 * t)
      g = Math.round(68 * t)
      b = Math.round(68 * t)
    }
    img.data[i * 4] = r
    img.data[i * 4 + 1] = g
    img.data[i * 4 + 2] = b
    img.data[i * 4 + 3] = 255
  }
  ctx.putImageData(img, 0, 0)
}

function onBoardChange(canvas: HTMLCanvasElement) {
  const processed = preprocessCanvasToMnist(canvas)
  inputPixels.value = Array.from(processed)
  draw28x28Preview(inputPixels.value)
}

function loadSampleDigit(digit: number) {
  const found = samples.find((s) => s.digit === digit)
  if (!found || !drawingRef.value) return
  drawingRef.value.loadPixels(found.pixels)
}

function onHoverNode(payload: NodeSelectPayload | null) {
  hoveredNeuron.value = payload
  if (payload && payload.layerIdx === 1) {
    selectedHidden1Idx.value = payload.nodeIdx
  }
}

function onSelectNode(payload: NodeSelectPayload) {
  if (payload.layerIdx === 1) {
    selectedHidden1Idx.value = payload.nodeIdx
  }
}

watch(selectedHidden1Idx, (idx) => {
  drawReceptiveField(idx)
})

onMounted(() => {
  // Load sample '3' initially so presenter immediately sees live activations & weights
  loadSampleDigit(3)
  drawReceptiveField(selectedHidden1Idx.value)
})

const layerNames = ['Вхідний шар', 'Прихований шар 1', 'Прихований шар 2', 'Вихідний шар (0–9)']
const nodeLabels = [
  undefined,
  undefined,
  undefined,
  ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9'],
]
</script>

<template>
  <div class="space-y-5">
    <!-- Top Section: Interactive Whiteboard + Prediction + Inspector -->
    <div class="grid grid-cols-1 gap-4 lg:grid-cols-12">
      <!-- Left: Whiteboard -->
      <UiCard class="p-4 lg:col-span-4">
        <div class="mb-3 flex items-center justify-between">
          <div>
            <h2 class="text-base font-semibold text-zinc-100">Інтерактивна дошка (Whiteboard)</h2>
            <p class="text-xs text-zinc-400">Намалюйте цифру від 0 до 9 чорним маркером</p>
          </div>
          <UiBadge variant="success">
            Точність тесту: {{ (modelData.testAccuracy * 100).toFixed(1) }}%
          </UiBadge>
        </div>

        <DrawingCanvas ref="drawingRef" @change="onBoardChange" />

        <div class="mt-3 pt-3 border-t border-zinc-800">
          <div class="mb-1.5 text-xs font-medium text-zinc-400">Або завантажте зразок із датасету MNIST:</div>
          <div class="grid grid-cols-5 gap-1.5">
            <UiButton
              v-for="d in 10"
              :key="d - 1"
              size="sm"
              variant="secondary"
              class="font-mono"
              @click="loadSampleDigit(d - 1)"
            >
              {{ d - 1 }}
            </UiButton>
          </div>
        </div>
      </UiCard>

      <!-- Middle: 28x28 Input Preview & Output Probabilities -->
      <UiCard class="p-4 lg:col-span-5">
        <div class="mb-3 flex items-start justify-between gap-4">
          <div>
            <h2 class="text-base font-semibold text-zinc-100">Прогноз нейронної мережі</h2>
            <p class="text-xs text-zinc-400">
              Архітектура: <span class="font-mono text-zinc-200">784 → 32 → 16 → 10</span> (усі шари з <MathFormula tex="\sigma(z)" />)
            </p>
          </div>
          <div class="flex items-center gap-3 rounded-lg border border-zinc-800 bg-zinc-950 px-3 py-2">
            <div>
              <div class="text-[10px] uppercase tracking-wider text-zinc-400">Відповідь</div>
              <div class="font-mono text-3xl font-bold leading-none text-emerald-400">
                {{ hasInk ? prediction.digit : '—' }}
              </div>
            </div>
            <div class="text-right">
              <div class="text-[10px] uppercase tracking-wider text-zinc-400">Активація</div>
              <div class="font-mono text-sm font-semibold text-zinc-200">
                {{ hasInk ? `${(prediction.confidence * 100).toFixed(1)}%` : '0.0%' }}
              </div>
            </div>
          </div>
        </div>

        <div class="grid grid-cols-1 gap-4 sm:grid-cols-12">
          <!-- 28x28 preprocessed input -->
          <div class="sm:col-span-4 flex flex-col items-center justify-center rounded-lg border border-zinc-800 bg-zinc-950 p-3">
            <div class="mb-2 text-xs font-medium text-zinc-300">Вхід 28×28 (784)</div>
            <canvas
              ref="previewCanvasRef"
              width="28"
              height="28"
              class="h-28 w-28 rounded border border-white/60 bg-black [image-rendering:pixelated]"
            />
            <span class="mt-2 text-center text-[11px] text-zinc-500">
              Центровано за центром мас
            </span>
          </div>

          <!-- 0-9 activation bars -->
          <div class="sm:col-span-8 space-y-1.5">
            <div
              v-for="(val, digit) in outputActivations"
              :key="digit"
              class="flex items-center gap-2 text-xs"
            >
              <span
                class="w-4 font-mono font-bold"
                :class="hasInk && digit === prediction.digit ? 'text-emerald-400' : 'text-zinc-400'"
              >
                {{ digit }}
              </span>
              <div class="h-3.5 flex-1 overflow-hidden rounded-full border border-zinc-800 bg-zinc-950">
                <div
                  class="h-full transition-all duration-150"
                  :class="hasInk && digit === prediction.digit ? 'bg-emerald-400' : 'bg-zinc-200/80'"
                  :style="{ width: `${Math.max(1, val * 100)}%` }"
                />
              </div>
              <span class="w-12 text-right font-mono text-[11px] text-zinc-300 tabular-nums">
                {{ (val * 100).toFixed(1) }}%
              </span>
            </div>
          </div>
        </div>
      </UiCard>

      <!-- Right: Neuron Receptive Field & Theory Box -->
      <UiCard class="p-4 lg:col-span-3 flex flex-col justify-between gap-3">
        <div>
          <h3 class="text-sm font-semibold text-zinc-100">Інспектор нейрона (Шар 1)</h3>
          <p class="text-xs text-zinc-400">
            Наведіть або клацніть на нейрон у 1-му прихованому шарі, щоб побачити його матрицю ваг 28×28
          </p>
        </div>

        <div class="flex items-center gap-3 rounded-lg border border-zinc-800 bg-zinc-950 p-3">
          <canvas
            ref="receptiveCanvasRef"
            width="28"
            height="28"
            class="h-24 w-24 shrink-0 rounded border border-zinc-700 bg-black [image-rendering:pixelated]"
          />
          <div class="space-y-1 text-xs">
            <div class="font-mono font-semibold text-zinc-100">
              Нейрон #{{ selectedHidden1Idx + 1 }}
            </div>
            <div class="text-zinc-400">
              Активація:
              <span class="font-mono text-zinc-100">
                {{ (forwardResult.activations[1]?.[selectedHidden1Idx] ?? 0).toFixed(3) }}
              </span>
            </div>
            <div class="text-zinc-400">
              Зсув (b):
              <span class="font-mono text-zinc-100">
                {{ (layers[0].biases[selectedHidden1Idx] ?? 0).toFixed(3) }}
              </span>
            </div>
            <div class="pt-1 text-[11px] text-zinc-500">
              Зелений = збуджує нейрон<br />
              Червоний = гальмує нейрон
            </div>
          </div>
        </div>

        <div v-if="hoveredNeuron" class="rounded-lg border border-zinc-800 bg-zinc-900/60 px-3 py-2 text-xs text-zinc-300">
          Наведено: <span class="font-semibold">{{ layerNames[hoveredNeuron.layerIdx] }}</span>,
          нейрон #{{ hoveredNeuron.nodeIdx + 1 }} — активація
          <span class="font-mono text-emerald-400">{{ hoveredNeuron.activation.toFixed(3) }}</span>
        </div>
        <div v-else class="rounded-lg border border-zinc-800/70 bg-zinc-900/40 px-3 py-2 text-[11px] text-zinc-400">
          Порада: на карті нижче білий колір нейрона означає активацію близьку до 1, чорний — до 0.
        </div>
      </UiCard>
    </div>

    <!-- Bottom Section: Shared NeuralNetworkViz -->
    <UiCard class="p-4">
      <div class="mb-2 flex flex-wrap items-center justify-between gap-2">
        <div>
          <h3 class="text-base font-semibold text-zinc-100">Візуалізація нейронної мережі в реальному часі</h3>
          <p class="text-xs text-zinc-400">
            Кожен нейрон обчислює <MathFormula tex="a = \sigma(\sum w_i x_i + b)" /> — ваги навчено на 60 000 цифр MNIST
          </p>
        </div>
        <div class="flex items-center gap-2 text-xs text-zinc-400">
          <span class="rounded bg-zinc-900 px-2 py-1 border border-zinc-800 font-mono">
            Макс. шкала ваги: ±1.2
          </span>
        </div>
      </div>

      <NeuralNetworkViz
        :layer-names="layerNames"
        :activations="forwardResult.activations"
        :weights="weightMatrices"
        :biases="biasVectors"
        :node-labels="nodeLabels"
        :max-visible-per-layer="[16, 32, 16, 10]"
        :max-weight-scale="1.2"
        :highlight-max-output="hasInk"
        :height="420"
        @hover-node="onHoverNode"
        @select-node="onSelectNode"
      />
    </UiCard>
  </div>
</template>
