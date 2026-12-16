<script setup lang="ts">
import { computed, onUnmounted, ref } from 'vue'
import { Pause, Play, RotateCcw, StepForward } from 'lucide-vue-next'
import { sigmoid, sigmoidDerivativeFromZ, softplus } from '@/lib/nn'
import UiCard from '@/components/ui/UiCard.vue'
import UiButton from '@/components/ui/UiButton.vue'
import UiSlider from '@/components/ui/UiSlider.vue'
import UiSwitch from '@/components/ui/UiSwitch.vue'
import UiBadge from '@/components/ui/UiBadge.vue'
import MathFormula from '@/components/ui/MathFormula.vue'

const props = withDefaults(
  defineProps<{
    section?: 'all' | 'sigmoid' | 'loss'
  }>(),
  { section: 'all' }
)

// --- Block A: Sigmoid interactive plot ---
const zVal = ref(0.8)
const showDerivative = ref(true)
const showAntiderivative = ref(false)

const sigVal = computed(() => sigmoid(zVal.value))
const sigDeriv = computed(() => sigmoidDerivativeFromZ(zVal.value))
const softplusVal = computed(() => softplus(zVal.value))

const SVG_W = 560
const SVG_H = 300
const Z_MIN = -7
const Z_MAX = 7
const Y_MIN = -0.2
const Y_MAX = 2.6

function mapZ(z: number): number {
  return 44 + ((z - Z_MIN) / (Z_MAX - Z_MIN)) * (SVG_W - 64)
}

function mapY(y: number): number {
  return SVG_H - 32 - ((y - Y_MIN) / (Y_MAX - Y_MIN)) * (SVG_H - 52)
}

function buildCurvePath(fn: (z: number) => number): string {
  const pts: string[] = []
  const steps = 140
  for (let i = 0; i <= steps; i++) {
    const z = Z_MIN + (i / steps) * (Z_MAX - Z_MIN)
    const y = fn(z)
    if (y > Y_MAX + 0.3 || y < Y_MIN - 0.3) continue
    pts.push(`${pts.length === 0 ? 'M' : 'L'} ${mapZ(z).toFixed(1)} ${mapY(y).toFixed(1)}`)
  }
  return pts.join(' ')
}

const sigmoidPath = computed(() => buildCurvePath(sigmoid))
const derivPath = computed(() => buildCurvePath(sigmoidDerivativeFromZ))
const softplusPath = computed(() => buildCurvePath(softplus))

const tangentLine = computed(() => {
  const z0 = zVal.value
  const y0 = sigVal.value
  const slope = sigDeriv.value
  const dz = 2.2
  return {
    x1: mapZ(z0 - dz),
    y1: mapY(y0 - slope * dz),
    x2: mapZ(z0 + dz),
    y2: mapY(y0 + slope * dz),
  }
})

// --- Block B: Loss function & Learning rate simulator ---
// Simple 1D convex quadratic L(w) = 0.5 * (w - 1.5)^2 + 0.3 so eta behavior is crystal clear:
// L'(w) = w - 1.5; optimal eta = 1.0 reaches minimum in 1 step; eta > 2.0 diverges; eta in (1, 2) oscillates
const lrEta = ref(0.35)
const startW = ref(-2.2)
const currentW = ref(-2.2)
const historyW = ref<number[]>([-2.2])
const isPlaying = ref(false)
let timer: number | null = null

function lossFn(w: number): number {
  return 0.5 * (w - 1.5) ** 2 + 0.25
}

function lossDeriv(w: number): number {
  return w - 1.5
}

const LW = 560
const LH = 270
const W_MIN = -3.5
const W_MAX = 6.5
const L_MIN = 0
const L_MAX = 14

function mapW(w: number): number {
  return 44 + ((w - W_MIN) / (W_MAX - W_MIN)) * (LW - 64)
}

function mapL(l: number): number {
  return LH - 30 - ((l - L_MIN) / (L_MAX - L_MIN)) * (LH - 48)
}

const lossCurvePath = computed(() => {
  const pts: string[] = []
  for (let i = 0; i <= 140; i++) {
    const w = W_MIN + (i / 140) * (W_MAX - W_MIN)
    const l = Math.min(L_MAX, lossFn(w))
    pts.push(`${i === 0 ? 'M' : 'L'} ${mapW(w).toFixed(1)} ${mapL(l).toFixed(1)}`)
  }
  return pts.join(' ')
})

function stepDescent() {
  if (Math.abs(currentW.value - 1.5) > 25) {
    pauseDescent()
    return
  }
  const next = currentW.value - lrEta.value * lossDeriv(currentW.value)
  currentW.value = next
  historyW.value = [...historyW.value.slice(-18), next]
}

function togglePlay() {
  if (isPlaying.value) {
    pauseDescent()
  } else {
    isPlaying.value = true
    timer = window.setInterval(() => {
      stepDescent()
      if (Math.abs(currentW.value - 1.5) < 0.002 || Math.abs(currentW.value) > 20) {
        pauseDescent()
      }
    }, 320)
  }
}

function pauseDescent() {
  isPlaying.value = false
  if (timer !== null) {
    clearInterval(timer)
    timer = null
  }
}

function resetDescent() {
  pauseDescent()
  currentW.value = startW.value
  historyW.value = [startW.value]
}

function applyLrPreset(eta: number) {
  lrEta.value = eta
  resetDescent()
}

const lrStatus = computed(() => {
  if (lrEta.value < 0.15) return { text: 'Замалий крок: спуск дуже повільний', variant: 'secondary' as const }
  if (lrEta.value <= 1.2) return { text: 'Хороший крок: стабільна збіжність до мінімуму', variant: 'success' as const }
  if (lrEta.value < 2.0) return { text: 'Великий крок: коливання навколо мінімуму', variant: 'secondary' as const }
  return { text: 'Критично великий крок (η ≥ 2): розбіжність!', variant: 'danger' as const }
})

onUnmounted(pauseDescent)
</script>

<template>
  <div class="space-y-5">
    <!-- Block A: Sigmoid + Derivation + Derivative & Antiderivative -->
    <div v-if="props.section !== 'loss'" class="grid grid-cols-1 gap-4 lg:grid-cols-12">
      <!-- Graph -->
      <UiCard class="p-5 lg:col-span-7 space-y-4">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 class="text-base font-semibold text-zinc-100">Сигмоїдна функція, її похідна та первісна</h2>
            <p class="text-xs text-zinc-400">Область значень (0, 1), гладкість всюди та зсув дотичної в точці z</p>
          </div>
          <div class="flex flex-wrap items-center gap-4">
            <UiSwitch v-model="showDerivative" label="Похідна σ'(z)" />
            <UiSwitch v-model="showAntiderivative" label="Первісна ln(1+eᶻ)" />
          </div>
        </div>

        <div class="overflow-hidden rounded-xl border border-zinc-800 bg-[#050608] p-2">
          <svg :viewBox="`0 0 ${SVG_W} ${SVG_H}`" class="w-full h-auto">
            <!-- Horizontal grid lines y=0, 0.25, 0.5, 1, 2 -->
            <g v-for="yTick in [0, 0.25, 0.5, 1, 2]" :key="yTick">
              <line
                :x1="mapZ(Z_MIN)"
                :y1="mapY(yTick)"
                :x2="mapZ(Z_MAX)"
                :y2="mapY(yTick)"
                :stroke="yTick === 0 ? '#52525b' : yTick === 1 ? '#3f3f46' : '#18181b'"
                :stroke-dasharray="yTick === 1 ? '4 4' : undefined"
                stroke-width="1"
              />
              <text :x="mapZ(Z_MIN) - 8" :y="mapY(yTick) + 4" text-anchor="end" class="fill-zinc-400 font-mono text-[10px]">
                {{ yTick }}
              </text>
            </g>

            <!-- Vertical axis z=0 -->
            <line
              :x1="mapZ(0)"
              :y1="mapY(Y_MIN)"
              :x2="mapZ(0)"
              :y2="mapY(Y_MAX)"
              stroke="#52525b"
              stroke-width="1"
            />
            <g v-for="zTick in [-6, -4, -2, 0, 2, 4, 6]" :key="zTick">
              <text :x="mapZ(zTick)" :y="SVG_H - 10" text-anchor="middle" class="fill-zinc-400 font-mono text-[10px]">
                {{ zTick }}
              </text>
            </g>

            <!-- Softplus (antiderivative) -->
            <path
              v-if="showAntiderivative"
              :d="softplusPath"
              fill="none"
              stroke="#38bdf8"
              stroke-width="2"
              stroke-dasharray="5 3"
            />

            <!-- Derivative sigma'(z) -->
            <path
              v-if="showDerivative"
              :d="derivPath"
              fill="none"
              stroke="#f59e0b"
              stroke-width="2"
            />

            <!-- Sigmoid curve -->
            <path :d="sigmoidPath" fill="none" stroke="#22c55e" stroke-width="2.8" />

            <!-- Tangent line at zVal -->
            <line
              :x1="tangentLine.x1"
              :y1="tangentLine.y1"
              :x2="tangentLine.x2"
              :y2="tangentLine.y2"
              stroke="#e4e4e7"
              stroke-width="1.5"
              stroke-dasharray="4 3"
            />

            <!-- Active vertical guide & points -->
            <line
              :x1="mapZ(zVal)"
              :y1="mapY(0)"
              :x2="mapZ(zVal)"
              :y2="mapY(sigVal)"
              stroke="#71717a"
              stroke-dasharray="3 3"
            />
            <circle :cx="mapZ(zVal)" :cy="mapY(sigVal)" r="6" fill="#22c55e" stroke="#ffffff" stroke-width="2" />
            <circle
              v-if="showDerivative"
              :cx="mapZ(zVal)"
              :cy="mapY(sigDeriv)"
              r="5"
              fill="#f59e0b"
              stroke="#ffffff"
              stroke-width="1.5"
            />
          </svg>
        </div>

        <div class="grid grid-cols-1 gap-3 sm:grid-cols-12 items-center">
          <div class="sm:col-span-6">
            <UiSlider
              v-model="zVal"
              :min="-6.5"
              :max="6.5"
              :step="0.1"
              label="Точка z"
              :value-display="zVal.toFixed(1)"
            />
          </div>
          <div class="sm:col-span-6 grid grid-cols-3 gap-2 text-center font-mono text-xs">
            <div class="rounded-lg border border-emerald-500/30 bg-emerald-500/10 p-2">
              <div class="text-[10px] text-zinc-400">σ(z)</div>
              <div class="font-bold text-emerald-300">{{ sigVal.toFixed(4) }}</div>
            </div>
            <div class="rounded-lg border border-amber-500/30 bg-amber-500/10 p-2">
              <div class="text-[10px] text-zinc-400">σ'(z)</div>
              <div class="font-bold text-amber-300">{{ sigDeriv.toFixed(4) }}</div>
            </div>
            <div class="rounded-lg border border-sky-500/30 bg-sky-500/10 p-2">
              <div class="text-[10px] text-zinc-400">∫σ(z)dz</div>
              <div class="font-bold text-sky-300">{{ softplusVal.toFixed(3) }}</div>
            </div>
          </div>
        </div>
      </UiCard>

      <!-- Derivation from ln(p/(1-p)) + Properties -->
      <UiCard class="p-5 lg:col-span-5 space-y-3.5">
        <h3 class="text-base font-semibold text-zinc-100">Виведення з логарифму шансів (log-odds)</h3>

        <div class="rounded-lg border border-zinc-800 bg-zinc-950 p-3.5 text-sm space-y-2">
          <div class="text-xs text-zinc-400">1. Задаємо лінійний зв'язок для логарифму шансів <MathFormula tex="p \in (0, 1)" />:</div>
          <MathFormula tex="\ln\left(\frac{p}{1 - p}\right) = z" :display-mode="true" />
          <div class="text-xs text-zinc-400">2. Експоненціюємо обидві частини:</div>
          <MathFormula tex="\frac{p}{1 - p} = e^{z} \implies p = e^{z}(1 - p) = e^{z} - p e^{z}" :display-mode="true" />
          <div class="text-xs text-zinc-400">3. Виражаємо <MathFormula tex="p" /> і ділимо чисельник та знаменник на <MathFormula tex="e^z" />:</div>
          <MathFormula tex="p(1 + e^{z}) = e^{z} \implies \sigma(z) = \frac{e^{z}}{1 + e^{z}} = \frac{1}{1 + e^{-z}}" :display-mode="true" class="text-emerald-300" />
        </div>

        <div class="grid grid-cols-1 gap-2.5 text-xs">
          <div class="rounded-lg border border-zinc-800 bg-zinc-900/60 p-3">
            <div class="font-semibold text-amber-300 mb-1">Похідна через саму функцію:</div>
            <MathFormula tex="\sigma'(z) = \sigma(z)\bigl(1 - \sigma(z)\bigr), \quad \max \sigma'(0) = \frac{1}{4}" :display-mode="true" />
            <p class="text-zinc-400">
              Дуже швидко рахується при backpropagation, бо <MathFormula tex="\sigma(z)" /> вже відоме з прямого проходу.
            </p>
          </div>
          <div class="rounded-lg border border-zinc-800 bg-zinc-900/60 p-3">
            <div class="font-semibold text-sky-300 mb-1">Первісна (Softplus):</div>
            <MathFormula tex="\int \frac{1}{1 + e^{-z}}\,dz = \int \frac{e^{z}}{1 + e^{z}}\,dz = \ln(1 + e^{z}) + C" :display-mode="true" />
          </div>
        </div>
      </UiCard>
    </div>

    <!-- Block B: Loss Function L(W) and Learning Rate -->
    <div v-if="props.section !== 'sigmoid'" class="grid grid-cols-1 gap-4 lg:grid-cols-12">
      <UiCard class="p-5 lg:col-span-5 space-y-4">
        <div>
          <h3 class="text-base font-semibold text-zinc-100">Функція втрат (Loss Function) та Learning Rate</h3>
          <p class="text-xs text-zinc-400">Як ми вимірюємо помилку всієї мережі одним числом</p>
        </div>

        <div class="rounded-lg border border-zinc-800 bg-zinc-950 p-3.5 space-y-2 text-xs">
          <div class="text-zinc-300 font-medium">Середньоквадратична похибка (MSE):</div>
          <MathFormula tex="L(W) = \frac{1}{m}\sum_{i=1}^{m}\left(\hat{y}_i - y_i\right)^2" :display-mode="true" class="text-emerald-300" />
          <p class="text-zinc-400 leading-relaxed">
            де <MathFormula tex="m" /> — кількість навчальних прикладів (data points),
            <MathFormula tex="\hat{y}_i" /> — прогноз мережі, а <MathFormula tex="y_i" /> — правильна відповідь.
            Для MNIST з 10 виходами сума береться по всіх 10 нейронах.
          </p>
        </div>

        <div class="rounded-lg border border-zinc-800 bg-zinc-950 p-3.5 space-y-2 text-xs">
          <div class="text-zinc-300 font-medium">Правило оновлення ваги (Learning Rate <MathFormula tex="\eta" />):</div>
          <MathFormula tex="w_{\text{new}} = w_{\text{old}} - \eta\,\frac{\partial L}{\partial w}" :display-mode="true" />
          <p class="text-zinc-400">
            Параметр <MathFormula tex="\eta" /> визначає довжину кроку вздовж антиградієнта.
          </p>
        </div>

        <div class="space-y-3 pt-1">
          <UiSlider
            v-model="lrEta"
            :min="0.03"
            :max="2.1"
            :step="0.02"
            label="Швидкість навчання η (Learning Rate)"
            :value-display="lrEta.toFixed(2)"
          />
          <UiSlider
            v-model="startW"
            :min="-3.2"
            :max="5.8"
            :step="0.1"
            label="Початкова вага w₀"
            :value-display="startW.toFixed(1)"
            @update:model-value="resetDescent"
          />

          <div class="flex flex-wrap gap-2">
            <UiButton size="sm" variant="secondary" @click="applyLrPreset(0.08)">Замалий η (0.08)</UiButton>
            <UiButton size="sm" variant="secondary" @click="applyLrPreset(0.45)">Оптимальний η (0.45)</UiButton>
            <UiButton size="sm" variant="secondary" @click="applyLrPreset(2.05)">Завеликий η (2.05)</UiButton>
          </div>
        </div>
      </UiCard>

      <!-- Learning rate simulator plot -->
      <UiCard class="p-5 lg:col-span-7 space-y-3">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h3 class="text-base font-semibold text-zinc-100">Симулятор впливу кроку η на збіжність</h3>
            <p class="text-xs text-zinc-400">Модельна функція втрат <MathFormula tex="L(w) = \frac{1}{2}(w - 1.5)^2 + 0.25" /> (мінімум при <MathFormula tex="w^* = 1.5" />)</p>
          </div>
          <UiBadge :variant="lrStatus.variant">{{ lrStatus.text }}</UiBadge>
        </div>

        <div class="overflow-hidden rounded-xl border border-zinc-800 bg-[#050608] p-2">
          <svg :viewBox="`0 0 ${LW} ${LH}`" class="w-full h-auto">
            <!-- Optimal minimum marker -->
            <line
              :x1="mapW(1.5)"
              :y1="mapL(0)"
              :x2="mapW(1.5)"
              :y2="mapL(L_MAX)"
              stroke="#22c55e"
              stroke-dasharray="4 4"
              stroke-opacity="0.45"
            />
            <text :x="mapW(1.5)" y="16" text-anchor="middle" class="fill-emerald-400 font-mono text-[10px]">
              min w*=1.5
            </text>

            <!-- Axes -->
            <line :x1="mapW(W_MIN)" :y1="mapL(0)" :x2="mapW(W_MAX)" :y2="mapL(0)" stroke="#3f3f46" />
            <g v-for="wt in [-3, -1.5, 0, 1.5, 3, 4.5, 6]" :key="wt">
              <text :x="mapW(wt)" :y="LH - 8" text-anchor="middle" class="fill-zinc-500 font-mono text-[10px]">
                {{ wt }}
              </text>
            </g>

            <!-- Loss parabola -->
            <path :d="lossCurvePath" fill="none" stroke="#60a5fa" stroke-width="2.5" />

            <!-- Descent trajectory jumps -->
            <g v-for="(wPt, idx) in historyW" :key="idx">
              <line
                v-if="idx > 0"
                :x1="mapW(historyW[idx - 1])"
                :y1="mapL(Math.min(L_MAX, lossFn(historyW[idx - 1])))"
                :x2="mapW(wPt)"
                :y2="mapL(Math.min(L_MAX, lossFn(wPt)))"
                stroke="#f59e0b"
                stroke-width="1.5"
                stroke-dasharray="3 2"
                stroke-opacity="0.85"
              />
              <circle
                :cx="mapW(wPt)"
                :cy="mapL(Math.min(L_MAX, lossFn(wPt)))"
                :r="idx === historyW.length - 1 ? 6.5 : 3.5"
                :fill="idx === historyW.length - 1 ? '#ef4444' : '#fbbf24'"
                stroke="#ffffff"
                stroke-width="1.5"
              />
            </g>
          </svg>
        </div>

        <div class="flex flex-wrap items-center justify-between gap-3">
          <div class="flex items-center gap-2">
            <UiButton size="sm" @click="togglePlay">
              <component :is="isPlaying ? Pause : Play" class="h-3.5 w-3.5" />
              {{ isPlaying ? 'Пауза' : 'Запустити' }}
            </UiButton>
            <UiButton size="sm" variant="secondary" @click="stepDescent">
              <StepForward class="h-3.5 w-3.5" />
              1 крок
            </UiButton>
            <UiButton size="sm" variant="outline" @click="resetDescent">
              <RotateCcw class="h-3.5 w-3.5" />
              Скинути
            </UiButton>
          </div>

          <div class="flex items-center gap-4 font-mono text-xs text-zinc-300">
            <span>Кроків: <strong>{{ historyW.length - 1 }}</strong></span>
            <span>w = <strong>{{ currentW.toFixed(3) }}</strong></span>
            <span>L(w) = <strong>{{ lossFn(currentW).toFixed(4) }}</strong></span>
          </div>
        </div>
      </UiCard>
    </div>
  </div>
</template>
