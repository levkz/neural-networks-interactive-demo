<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { ChevronLeft, ChevronRight } from 'lucide-vue-next'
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

// Precompute static composed effective weight maps back to 784 input pixels:
// effW1[j] = W1[j]
// effW2[k] = sum_j W2[k][j] * effW1[j]
// effW3[c] = sum_k W3[c][k] * effW2[k]
const effW1: Float32Array[] = layers[0].weights.map((row) => Float32Array.from(row))

const effW2: Float32Array[] = layers[1].weights.map((row2) => {
  const acc = new Float32Array(784)
  for (let j = 0; j < row2.length; j++) {
    const w = row2[j]
    const w1 = effW1[j]
    for (let p = 0; p < 784; p++) {
      acc[p] += w * w1[p]
    }
  }
  return acc
})

const effW3: Float32Array[] = layers[2].weights.map((row3) => {
  const acc = new Float32Array(784)
  for (let k = 0; k < row3.length; k++) {
    const w = row3[k]
    const w2 = effW2[k]
    for (let p = 0; p < 784; p++) {
      acc[p] += w * w2[p]
    }
  }
  return acc
})

const drawingRef = ref<InstanceType<typeof DrawingCanvas> | null>(null)
const previewCanvasRef = ref<HTMLCanvasElement | null>(null)
const inspectorCanvasRef = ref<HTMLCanvasElement | null>(null)
const stripCanvas1Ref = ref<HTMLCanvasElement | null>(null)
const stripCanvas2Ref = ref<HTMLCanvasElement | null>(null)
const stripCanvas3Ref = ref<HTMLCanvasElement | null>(null)

const inputPixels = ref<number[]>(new Array(784).fill(0))
const hoveredNeuron = ref<NodeSelectPayload | null>(null)
const inspectorMode = ref<'weights' | 'grad'>('weights')

const selectedHidden1Idx = ref<number>(0)
const selectedHidden2Idx = ref<number>(0)
const selectedOutputIdx = ref<number>(3)
const activeInspector = ref<{ layerIdx: number; nodeIdx: number }>({ layerIdx: 3, nodeIdx: 3 })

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

// Compute live gradient dz^(L)_n / dx using Chain Rule with current sigmoid derivatives a*(1-a)
function computeLocalGradient(layerIdx: number, nodeIdx: number): Float32Array {
  const acts = forwardResult.value.activations
  if (layerIdx === 1) {
    return effW1[nodeIdx] ?? new Float32Array(784)
  }
  const a1 = acts[1] ?? []
  if (layerIdx === 2) {
    const row2 = layers[1].weights[nodeIdx] ?? []
    const acc = new Float32Array(784)
    for (let j = 0; j < row2.length; j++) {
      const s1 = a1[j] ?? 0
      const coeff = row2[j] * s1 * (1 - s1)
      const w1 = effW1[j]
      for (let p = 0; p < 784; p++) {
        acc[p] += coeff * w1[p]
      }
    }
    return acc
  }
  if (layerIdx === 3) {
    const a2 = acts[2] ?? []
    const row3 = layers[2].weights[nodeIdx] ?? []
    // Accumulate effective weight back onto layer 1 neurons: c_j = sum_k W3[c][k] * a2[k]*(1-a2[k]) * W2[k][j] * a1[j]*(1-a1[j])
    const coeff1 = new Float32Array(32)
    for (let k = 0; k < row3.length; k++) {
      const s2 = a2[k] ?? 0
      const d2 = row3[k] * s2 * (1 - s2)
      const row2 = layers[1].weights[k]
      for (let j = 0; j < 32; j++) {
        coeff1[j] += d2 * row2[j]
      }
    }
    const acc = new Float32Array(784)
    for (let j = 0; j < 32; j++) {
      const s1 = a1[j] ?? 0
      const c = coeff1[j] * s1 * (1 - s1)
      const w1 = effW1[j]
      for (let p = 0; p < 784; p++) {
        acc[p] += c * w1[p]
      }
    }
    return acc
  }
  return new Float32Array(784)
}

function getLayerMap(layerIdx: number, nodeIdx: number): Float32Array {
  if (inspectorMode.value === 'grad') {
    return computeLocalGradient(layerIdx, nodeIdx)
  }
  if (layerIdx === 1) return effW1[nodeIdx] ?? new Float32Array(784)
  if (layerIdx === 2) return effW2[nodeIdx] ?? new Float32Array(784)
  if (layerIdx === 3) return effW3[nodeIdx] ?? new Float32Array(784)
  return new Float32Array(784)
}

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

function drawWeightMapOnCanvas(canvas: HTMLCanvasElement | null, vec: Float32Array) {
  if (!canvas) return
  const ctx = canvas.getContext('2d')!
  const img = ctx.createImageData(28, 28)

  // Dynamic 98th percentile absolute normalization for vivid contrast across all layers
  const absVals = Array.from(vec, (v) => Math.abs(v)).sort((a, b) => a - b)
  const p98 = absVals[Math.floor(absVals.length * 0.98)] ?? 0
  const maxAbs = Math.max(p98, absVals[absVals.length - 1] * 0.5, 1e-5)

  for (let i = 0; i < 784; i++) {
    const w = vec[i] ?? 0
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

function drawInputPixelHighlight(canvas: HTMLCanvasElement | null, pixelIdx: number) {
  if (!canvas) return
  const ctx = canvas.getContext('2d')!
  const img = ctx.createImageData(28, 28)
  const px = pixelIdx % 28
  const py = Math.floor(pixelIdx / 28)

  for (let y = 0; y < 28; y++) {
    for (let x = 0; x < 28; x++) {
      const i = y * 28 + x
      const v = Math.round(Math.max(0, Math.min(1, inputPixels.value[i] ?? 0)) * 120)
      const p = i * 4
      if (i === pixelIdx) {
        img.data[p] = 34
        img.data[p + 1] = 211
        img.data[p + 2] = 94
      } else if (x === px || y === py) {
        img.data[p] = Math.max(v, 22)
        img.data[p + 1] = Math.max(v, 55)
        img.data[p + 2] = Math.max(v, 35)
      } else {
        img.data[p] = v
        img.data[p + 1] = v
        img.data[p + 2] = v
      }
      img.data[p + 3] = 255
    }
  }
  ctx.putImageData(img, 0, 0)
}

function renderAllInspectorCanvases() {
  const { layerIdx, nodeIdx } = activeInspector.value
  if (layerIdx === 0) {
    drawInputPixelHighlight(inspectorCanvasRef.value, nodeIdx)
  } else {
    drawWeightMapOnCanvas(inspectorCanvasRef.value, getLayerMap(layerIdx, nodeIdx))
  }
  drawWeightMapOnCanvas(stripCanvas1Ref.value, getLayerMap(1, selectedHidden1Idx.value))
  drawWeightMapOnCanvas(stripCanvas2Ref.value, getLayerMap(2, selectedHidden2Idx.value))
  drawWeightMapOnCanvas(stripCanvas3Ref.value, getLayerMap(3, selectedOutputIdx.value))
}

function focusLayerNode(layerIdx: number, nodeIdx: number) {
  activeInspector.value = { layerIdx, nodeIdx }
  if (layerIdx === 1) selectedHidden1Idx.value = nodeIdx
  else if (layerIdx === 2) selectedHidden2Idx.value = nodeIdx
  else if (layerIdx === 3) selectedOutputIdx.value = nodeIdx
}

function stepNode(layerIdx: number, delta: number) {
  if (layerIdx === 1) {
    const next = (selectedHidden1Idx.value + delta + 32) % 32
    focusLayerNode(1, next)
  } else if (layerIdx === 2) {
    const next = (selectedHidden2Idx.value + delta + 16) % 16
    focusLayerNode(2, next)
  } else if (layerIdx === 3) {
    const next = (selectedOutputIdx.value + delta + 10) % 10
    focusLayerNode(3, next)
  }
}

function onBoardChange(canvas: HTMLCanvasElement) {
  const processed = preprocessCanvasToMnist(canvas)
  inputPixels.value = Array.from(processed)
  draw28x28Preview(inputPixels.value)
  if (hasInk.value) {
    selectedOutputIdx.value = prediction.value.digit
    if (activeInspector.value.layerIdx === 3) {
      activeInspector.value = { layerIdx: 3, nodeIdx: prediction.value.digit }
    }
  }
}

function loadSampleDigit(digit: number) {
  const found = samples.find((s) => s.digit === digit)
  if (!found || !drawingRef.value) return
  drawingRef.value.loadPixels(found.pixels)
}

function onHoverNode(payload: NodeSelectPayload | null) {
  hoveredNeuron.value = payload
  if (payload) {
    focusLayerNode(payload.layerIdx, payload.nodeIdx)
  }
}

function onSelectNode(payload: NodeSelectPayload) {
  focusLayerNode(payload.layerIdx, payload.nodeIdx)
}

const inspectorMeta = computed(() => {
  const { layerIdx, nodeIdx } = activeInspector.value
  const act = forwardResult.value.activations[layerIdx]?.[nodeIdx] ?? 0
  const bias = layerIdx > 0 ? layers[layerIdx - 1]?.biases[nodeIdx] : undefined
  let title = `Нейрон #${nodeIdx + 1}`
  let formula = 'W_1'
  if (layerIdx === 0) {
    const row = Math.floor(nodeIdx / 28)
    const col = nodeIdx % 28
    title = `Піксель (${row}, ${col})`
    formula = 'x_{r,c}'
  } else if (layerIdx === 1) {
    formula = inspectorMode.value === 'grad' ? '\\partial z^{(1)} / \\partial x' : 'W_1'
  } else if (layerIdx === 2) {
    formula = inspectorMode.value === 'grad' ? '\\partial z^{(2)} / \\partial x' : 'W_2 \\cdot W_1'
  } else if (layerIdx === 3) {
    title = `Цифра ${nodeIdx}`
    formula = inspectorMode.value === 'grad' ? '\\partial z^{(3)} / \\partial x' : 'W_3 \\cdot W_2 \\cdot W_1'
  }
  return { layerIdx, nodeIdx, act, bias, title, formula }
})

watch(
  [activeInspector, selectedHidden1Idx, selectedHidden2Idx, selectedOutputIdx, inspectorMode, inputPixels],
  renderAllInspectorCanvases,
  { deep: true, flush: 'post' }
)

onMounted(() => {
  loadSampleDigit(3)
  renderAllInspectorCanvases()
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
    <!-- Top Section: Interactive Whiteboard + Prediction + Multi-Layer Inspector -->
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
              class="flex items-center gap-2 text-xs cursor-pointer rounded px-1 hover:bg-zinc-900/70"
              @click="focusLayerNode(3, digit)"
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

      <!-- Right: Multi-Layer Neuron Inspector -->
      <UiCard class="p-4 lg:col-span-3 flex flex-col justify-between gap-3">
        <div class="space-y-2">
          <div class="flex items-center justify-between gap-2">
            <h3 class="text-sm font-semibold text-zinc-100">Інспектор нейрона</h3>
            <UiBadge variant="secondary">{{ layerNames[inspectorMeta.layerIdx] }}</UiBadge>
          </div>
          <p class="text-xs text-zinc-400">
            Наведіть або клацніть на нейрон будь-якого шару, щоб побачити його накладений вплив 28×28
          </p>

          <!-- Projection Mode Toggle -->
          <div class="grid grid-cols-2 gap-1.5 pt-0.5">
            <UiButton
              size="sm"
              class="text-[11px] h-7 px-2"
              :variant="inspectorMode === 'weights' ? 'default' : 'secondary'"
              @click="inspectorMode = 'weights'"
            >
              Накладання (W)
            </UiButton>
            <UiButton
              size="sm"
              class="text-[11px] h-7 px-2"
              :variant="inspectorMode === 'grad' ? 'default' : 'secondary'"
              @click="inspectorMode = 'grad'"
            >
              Градієнт ∂z/∂x
            </UiButton>
          </div>
        </div>

        <div class="flex items-center gap-3 rounded-lg border border-zinc-800 bg-zinc-950 p-3">
          <canvas
            ref="inspectorCanvasRef"
            width="28"
            height="28"
            class="h-24 w-24 shrink-0 rounded border border-zinc-700 bg-black [image-rendering:pixelated]"
          />
          <div class="space-y-1 text-xs min-w-0">
            <div class="font-mono font-semibold text-zinc-100 truncate">
              {{ inspectorMeta.title }}
            </div>
            <div class="text-zinc-400">
              Активація:
              <span class="font-mono text-zinc-100">
                {{ inspectorMeta.act.toFixed(3) }}
              </span>
            </div>
            <div v-if="inspectorMeta.bias !== undefined" class="text-zinc-400">
              Зсув (b):
              <span class="font-mono text-zinc-100">
                {{ inspectorMeta.bias.toFixed(3) }}
              </span>
            </div>
            <div class="text-[11px] text-emerald-300/90 pt-0.5">
              <MathFormula :tex="inspectorMeta.formula" />
            </div>
          </div>
        </div>

        <div class="rounded-lg border border-zinc-800/70 bg-zinc-900/40 px-3 py-2 text-[11px] text-zinc-400">
          <span class="text-emerald-400 font-medium">Зелений</span> = позитивний вплив,
          <span class="text-red-400 font-medium">червоний</span> = гальмівний вплив на активацію нейрона.
        </div>
      </UiCard>
    </div>

    <!-- Middle Strip: Synchronized 28x28 Influence Maps Across All 3 Weight Layers -->
    <UiCard class="p-4">
      <div class="mb-3 flex flex-wrap items-center justify-between gap-2">
        <div>
          <h3 class="text-sm font-semibold text-zinc-100">Вплив зображення по всіх шарах (28×28 проекція)</h3>
          <p class="text-xs text-zinc-400">
            Кожен наступний шар поєднує карти попереднього: прості штрихи (<MathFormula tex="W_1" />) → деталі (<MathFormula tex="W_2 W_1" />) → образ цифри (<MathFormula tex="W_3 W_2 W_1" />)
          </p>
        </div>
        <UiBadge variant="outline">
          {{ inspectorMode === 'weights' ? 'Матрична композиція ваг' : 'Локальний градієнт (Chain Rule)' }}
        </UiBadge>
      </div>

      <div class="grid grid-cols-1 gap-3 md:grid-cols-3">
        <!-- Layer 1 Card -->
        <div
          class="flex items-center gap-3 rounded-xl border p-3 transition-colors cursor-pointer"
          :class="
            activeInspector.layerIdx === 1
              ? 'border-emerald-500/60 bg-emerald-500/5'
              : 'border-zinc-800 bg-zinc-950/70 hover:border-zinc-700'
          "
          @click="focusLayerNode(1, selectedHidden1Idx)"
        >
          <canvas
            ref="stripCanvas1Ref"
            width="28"
            height="28"
            class="h-20 w-20 shrink-0 rounded border border-zinc-700 bg-black [image-rendering:pixelated]"
          />
          <div class="flex-1 min-w-0 space-y-1.5 text-xs">
            <div class="flex items-center justify-between gap-1">
              <span class="font-semibold text-zinc-200 truncate">Прихований шар 1</span>
              <span class="font-mono text-[11px] text-zinc-400">
                <MathFormula :tex="inspectorMode === 'grad' ? '\\partial z_1/\\partial x' : 'W_1'" />
              </span>
            </div>
            <div class="flex items-center gap-1.5" @click.stop>
              <UiButton size="icon" variant="secondary" class="h-6 w-6" @click="stepNode(1, -1)">
                <ChevronLeft class="h-3.5 w-3.5" />
              </UiButton>
              <span class="font-mono text-xs text-zinc-100 min-w-[54px] text-center">
                #{{ selectedHidden1Idx + 1 }} / 32
              </span>
              <UiButton size="icon" variant="secondary" class="h-6 w-6" @click="stepNode(1, 1)">
                <ChevronRight class="h-3.5 w-3.5" />
              </UiButton>
            </div>
            <div class="font-mono text-[11px] text-zinc-400">
              a = <span class="text-zinc-100">{{ (forwardResult.activations[1]?.[selectedHidden1Idx] ?? 0).toFixed(3) }}</span>
            </div>
          </div>
        </div>

        <!-- Layer 2 Card -->
        <div
          class="flex items-center gap-3 rounded-xl border p-3 transition-colors cursor-pointer"
          :class="
            activeInspector.layerIdx === 2
              ? 'border-emerald-500/60 bg-emerald-500/5'
              : 'border-zinc-800 bg-zinc-950/70 hover:border-zinc-700'
          "
          @click="focusLayerNode(2, selectedHidden2Idx)"
        >
          <canvas
            ref="stripCanvas2Ref"
            width="28"
            height="28"
            class="h-20 w-20 shrink-0 rounded border border-zinc-700 bg-black [image-rendering:pixelated]"
          />
          <div class="flex-1 min-w-0 space-y-1.5 text-xs">
            <div class="flex items-center justify-between gap-1">
              <span class="font-semibold text-zinc-200 truncate">Прихований шар 2</span>
              <span class="font-mono text-[11px] text-zinc-400">
                <MathFormula :tex="inspectorMode === 'grad' ? '\\partial z_2/\\partial x' : 'W_2 W_1'" />
              </span>
            </div>
            <div class="flex items-center gap-1.5" @click.stop>
              <UiButton size="icon" variant="secondary" class="h-6 w-6" @click="stepNode(2, -1)">
                <ChevronLeft class="h-3.5 w-3.5" />
              </UiButton>
              <span class="font-mono text-xs text-zinc-100 min-w-[54px] text-center">
                #{{ selectedHidden2Idx + 1 }} / 16
              </span>
              <UiButton size="icon" variant="secondary" class="h-6 w-6" @click="stepNode(2, 1)">
                <ChevronRight class="h-3.5 w-3.5" />
              </UiButton>
            </div>
            <div class="font-mono text-[11px] text-zinc-400">
              a = <span class="text-zinc-100">{{ (forwardResult.activations[2]?.[selectedHidden2Idx] ?? 0).toFixed(3) }}</span>
            </div>
          </div>
        </div>

        <!-- Output Layer Card -->
        <div
          class="flex items-center gap-3 rounded-xl border p-3 transition-colors cursor-pointer"
          :class="
            activeInspector.layerIdx === 3
              ? 'border-emerald-500/60 bg-emerald-500/5'
              : 'border-zinc-800 bg-zinc-950/70 hover:border-zinc-700'
          "
          @click="focusLayerNode(3, selectedOutputIdx)"
        >
          <canvas
            ref="stripCanvas3Ref"
            width="28"
            height="28"
            class="h-20 w-20 shrink-0 rounded border border-zinc-700 bg-black [image-rendering:pixelated]"
          />
          <div class="flex-1 min-w-0 space-y-1.5 text-xs">
            <div class="flex items-center justify-between gap-1">
              <span class="font-semibold text-zinc-200 truncate">Вихідний шар (0–9)</span>
              <span class="font-mono text-[11px] text-zinc-400">
                <MathFormula :tex="inspectorMode === 'grad' ? '\\partial z_3/\\partial x' : 'W_3 W_2 W_1'" />
              </span>
            </div>
            <div class="flex items-center gap-1.5" @click.stop>
              <UiButton size="icon" variant="secondary" class="h-6 w-6" @click="stepNode(3, -1)">
                <ChevronLeft class="h-3.5 w-3.5" />
              </UiButton>
              <span class="font-mono text-xs text-emerald-300 font-bold min-w-[54px] text-center">
                Цифра {{ selectedOutputIdx }}
              </span>
              <UiButton size="icon" variant="secondary" class="h-6 w-6" @click="stepNode(3, 1)">
                <ChevronRight class="h-3.5 w-3.5" />
              </UiButton>
            </div>
            <div class="font-mono text-[11px] text-zinc-400">
              a = <span class="text-zinc-100">{{ (forwardResult.activations[3]?.[selectedOutputIdx] ?? 0).toFixed(3) }}</span>
            </div>
          </div>
        </div>
      </div>
    </UiCard>

    <!-- Bottom Section: Shared NeuralNetworkViz -->
    <UiCard class="p-4">
      <div class="mb-2 flex flex-wrap items-center justify-between gap-2">
        <div>
          <h3 class="text-base font-semibold text-zinc-100">Візуалізація нейронної мережі в реальному часі</h3>
          <p class="text-xs text-zinc-400">
            Кожен нейрон обчислює <MathFormula tex="a = \sigma(\sum w_i x_i + b)" /> — наводьте на нейрони будь-якого шару для інспекції
          </p>
        </div>
        <div class="flex items-center gap-2 text-xs text-zinc-400">
          <span v-if="hoveredNeuron" class="rounded bg-zinc-900 px-2 py-1 border border-zinc-700 font-mono text-zinc-200">
            {{ layerNames[hoveredNeuron.layerIdx] }} · #{{ hoveredNeuron.nodeIdx + 1 }} (a={{ hoveredNeuron.activation.toFixed(3) }})
          </span>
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
