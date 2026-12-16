<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'
import { Pause, Play, RotateCcw, StepForward } from 'lucide-vue-next'
import { sigmoid } from '@/lib/nn'
import UiCard from '@/components/ui/UiCard.vue'
import UiButton from '@/components/ui/UiButton.vue'
import UiSlider from '@/components/ui/UiSlider.vue'
import UiBadge from '@/components/ui/UiBadge.vue'
import MathFormula from '@/components/ui/MathFormula.vue'

const props = withDefaults(
  defineProps<{
    section?: 'all' | 'gradient' | 'backprop'
  }>(),
  { section: 'all' }
)

// --- 1D Non-convex L(w) & L'(w) ---
// L(w) = 0.12 w^4 - 0.15 w^3 - 0.9 w^2 + 0.35 w + 2.2
// L'(w) = 0.48 w^3 - 0.45 w^2 - 1.8 w + 0.35
function loss1D(w: number): number {
  return 0.12 * w ** 4 - 0.15 * w ** 3 - 0.9 * w ** 2 + 0.35 * w + 2.2
}

function deriv1D(w: number): number {
  return 0.48 * w ** 3 - 0.45 * w ** 2 - 1.8 * w + 0.35
}

// Critical points of L'(w) = 0 (found numerically for exact dashed lines)
const criticalPoints1D = computed(() => {
  const roots: number[] = []
  let prevW = -3.2
  let prevD = deriv1D(prevW)
  for (let w = -3.18; w <= 3.5; w += 0.02) {
    const d = deriv1D(w)
    if (prevD * d <= 0) {
      // Bisection refine
      let a = prevW
      let b = w
      let fa = prevD
      for (let k = 0; k < 20; k++) {
        const mid = 0.5 * (a + b)
        const fm = deriv1D(mid)
        if (fa * fm <= 0) b = mid
        else {
          a = mid
          fa = fm
        }
      }
      roots.push(0.5 * (a + b))
    }
    prevW = w
    prevD = d
  }
  return roots
})

const w1D = ref(-2.3)
const eta1D = ref(0.22)

const W1_MIN = -3.0
const W1_MAX = 3.5
const S1_W = 540
const S1_H_TOP = 165
const S1_H_BOT = 155

function mapW1D(w: number): number {
  return 40 + ((w - W1_MIN) / (W1_MAX - W1_MIN)) * (S1_W - 60)
}
function mapL1D(l: number): number {
  // L ranges roughly [-0.5, 5.5]
  return S1_H_TOP - 18 - ((l - -0.5) / 6.0) * (S1_H_TOP - 34)
}
function mapD1D(d: number): number {
  // L' ranges roughly [-6, 6]
  return S1_H_BOT - 20 - ((d - -6) / 12) * (S1_H_BOT - 34)
}

const pathL1D = computed(() => {
  const pts: string[] = []
  for (let i = 0; i <= 140; i++) {
    const w = W1_MIN + (i / 140) * (W1_MAX - W1_MIN)
    const l = Math.max(-0.5, Math.min(5.5, loss1D(w)))
    pts.push(`${i === 0 ? 'M' : 'L'} ${mapW1D(w).toFixed(1)} ${mapL1D(l).toFixed(1)}`)
  }
  return pts.join(' ')
})

const pathD1D = computed(() => {
  const pts: string[] = []
  for (let i = 0; i <= 140; i++) {
    const w = W1_MIN + (i / 140) * (W1_MAX - W1_MIN)
    const d = Math.max(-6, Math.min(6, deriv1D(w)))
    pts.push(`${i === 0 ? 'M' : 'L'} ${mapW1D(w).toFixed(1)} ${mapD1D(d).toFixed(1)}`)
  }
  return pts.join(' ')
})

function step1D() {
  const next = w1D.value - eta1D.value * deriv1D(w1D.value)
  w1D.value = Math.max(W1_MIN + 0.05, Math.min(W1_MAX - 0.05, next))
}

// --- 2D Non-convex Contour + Vector Field ---
const canvas2DRef = ref<HTMLCanvasElement | null>(null)
const eta2D = ref(0.14)
const pos2D = ref<{ w1: number; w2: number }>({ w1: -0.2, w2: 1.9 })
const path2D = ref<Array<{ w1: number; w2: number }>>([{ w1: -0.2, w2: 1.9 }])
const isPlaying2D = ref(false)
let timer2D: number | null = null

const R2_MIN = -2.4
const R2_MAX = 2.4

// 4-well asymmetric surface with local minima and a deeper global minimum
function loss2D(w1: number, w2: number): number {
  return 0.25 * (w1 * w1 - 1.8) ** 2 + 0.35 * (w2 * w2 - 1.4) ** 2 + 0.45 * w1 + 0.25 * w2 + 1.2
}

function grad2D(w1: number, w2: number): [number, number] {
  const dw1 = w1 * (w1 * w1 - 1.8) + 0.45
  const dw2 = 1.4 * w2 * (w2 * w2 - 1.4) + 0.25
  return [dw1, dw2]
}

const currentLoss2D = computed(() => loss2D(pos2D.value.w1, pos2D.value.w2))
const currentGrad2D = computed(() => grad2D(pos2D.value.w1, pos2D.value.w2))

function draw2DSurface() {
  const canvas = canvas2DRef.value
  if (!canvas) return
  const ctx = canvas.getContext('2d')
  if (!ctx) return
  const W = canvas.width
  const H = canvas.height

  // Render smooth contour heatmap
  const img = ctx.createImageData(W, H)
  for (let py = 0; py < H; py++) {
    const w2 = R2_MAX - (py / (H - 1)) * (R2_MAX - R2_MIN)
    for (let px = 0; px < W; px++) {
      const w1 = R2_MIN + (px / (W - 1)) * (R2_MAX - R2_MIN)
      const val = loss2D(w1, w2)
      const norm = Math.max(0, Math.min(1, (val - 0.2) / 5.5))
      // Contour stripes every 0.35
      const contour = Math.abs(((val * 2.8) % 1) - 0.5) < 0.04 ? 22 : 0

      // Dark blue/emerald valley -> warm amber/red peaks
      const r = Math.min(255, Math.round(14 + norm * 190 + contour))
      const g = Math.min(255, Math.round(45 + (1 - Math.abs(norm - 0.45) * 1.8) * 90 + contour))
      const b = Math.min(255, Math.round(75 + (1 - norm) * 120 + contour))
      const idx = (py * W + px) * 4
      img.data[idx] = r
      img.data[idx + 1] = g
      img.data[idx + 2] = b
      img.data[idx + 3] = 255
    }
  }
  ctx.putImageData(img, 0, 0)

  const toPx = (w1: number, w2: number) => ({
    x: ((w1 - R2_MIN) / (R2_MAX - R2_MIN)) * W,
    y: ((R2_MAX - w2) / (R2_MAX - R2_MIN)) * H,
  })

  // Draw -∇L vector field arrows
  ctx.strokeStyle = 'rgba(255, 255, 255, 0.35)'
  ctx.lineWidth = 1
  const gridSteps = 10
  for (let gy = 0; gy < gridSteps; gy++) {
    for (let gx = 0; gx < gridSteps; gx++) {
      const w1 = R2_MIN + ((gx + 0.5) / gridSteps) * (R2_MAX - R2_MIN)
      const w2 = R2_MIN + ((gy + 0.5) / gridSteps) * (R2_MAX - R2_MIN)
      const [dw1, dw2] = grad2D(w1, w2)
      const mag = Math.hypot(dw1, dw2) || 1
      const scale = Math.min(13, 4 + mag * 3)
      const dx = (-dw1 / mag) * scale
      const dy = (dw2 / mag) * scale // y inverted in canvas
      const p = toPx(w1, w2)
      ctx.beginPath()
      ctx.moveTo(p.x, p.y)
      ctx.lineTo(p.x + dx, p.y + dy)
      ctx.stroke()
    }
  }

  // Draw descent trajectory
  if (path2D.value.length > 1) {
    ctx.beginPath()
    path2D.value.forEach((pt, idx) => {
      const p = toPx(pt.w1, pt.w2)
      if (idx === 0) ctx.moveTo(p.x, p.y)
      else ctx.lineTo(p.x, p.y)
    })
    ctx.strokeStyle = '#facc15'
    ctx.lineWidth = 2.5
    ctx.stroke()
  }

  // Draw current ball
  const cur = toPx(pos2D.value.w1, pos2D.value.w2)
  ctx.beginPath()
  ctx.arc(cur.x, cur.y, 7, 0, Math.PI * 2)
  ctx.fillStyle = '#22c55e'
  ctx.fill()
  ctx.strokeStyle = '#ffffff'
  ctx.lineWidth = 2.5
  ctx.stroke()
}

function onCanvas2DClick(e: MouseEvent) {
  const canvas = canvas2DRef.value
  if (!canvas) return
  pause2D()
  const rect = canvas.getBoundingClientRect()
  const nx = (e.clientX - rect.left) / rect.width
  const ny = (e.clientY - rect.top) / rect.height
  const w1 = R2_MIN + nx * (R2_MAX - R2_MIN)
  const w2 = R2_MAX - ny * (R2_MAX - R2_MIN)
  pos2D.value = { w1, w2 }
  path2D.value = [{ w1, w2 }]
}

function step2D() {
  const [dw1, dw2] = grad2D(pos2D.value.w1, pos2D.value.w2)
  const nw1 = Math.max(R2_MIN, Math.min(R2_MAX, pos2D.value.w1 - eta2D.value * dw1))
  const nw2 = Math.max(R2_MIN, Math.min(R2_MAX, pos2D.value.w2 - eta2D.value * dw2))
  pos2D.value = { w1: nw1, w2: nw2 }
  path2D.value = [...path2D.value.slice(-80), { w1: nw1, w2: nw2 }]
  if (Math.hypot(dw1, dw2) < 0.01) pause2D()
}

function togglePlay2D() {
  if (isPlaying2D.value) {
    pause2D()
  } else {
    isPlaying2D.value = true
    timer2D = window.setInterval(step2D, 90)
  }
}

function pause2D() {
  isPlaying2D.value = false
  if (timer2D !== null) {
    clearInterval(timer2D)
    timer2D = null
  }
}

function reset2D(w1 = -0.2, w2 = 1.9) {
  pause2D()
  pos2D.value = { w1, w2 }
  path2D.value = [{ w1, w2 }]
}

watch([pos2D, path2D], draw2DSurface, { flush: 'post' })
onMounted(draw2DSurface)
onUnmounted(pause2D)

// --- Block B: Interactive Backpropagation (Chain Rule) ---
const bpX = ref(1.5)
const bpTarget = ref(0.85)
const bpW1 = ref(0.4)
const bpB1 = ref(0.1)
const bpW2 = ref(-0.7)
const bpB2 = ref(0.2)
const bpEta = ref(0.8)
const activeStep = ref(4)

const bp = computed(() => {
  const z1 = bpW1.value * bpX.value + bpB1.value
  const a1 = sigmoid(z1)
  const z2 = bpW2.value * a1 + bpB2.value
  const yHat = sigmoid(z2)
  const loss = (yHat - bpTarget.value) ** 2

  // Backward derivatives
  const dL_dyHat = 2 * (yHat - bpTarget.value)
  const dyHat_dz2 = yHat * (1 - yHat)
  const dL_dz2 = dL_dyHat * dyHat_dz2

  const dL_dw2 = dL_dz2 * a1
  const dL_db2 = dL_dz2

  const dz2_da1 = bpW2.value
  const da1_dz1 = a1 * (1 - a1)
  const dL_dz1 = dL_dz2 * dz2_da1 * da1_dz1

  const dL_dw1 = dL_dz1 * bpX.value
  const dL_db1 = dL_dz1

  return {
    z1,
    a1,
    z2,
    yHat,
    loss,
    dL_dyHat,
    dyHat_dz2,
    dL_dz2,
    dL_dw2,
    dL_db2,
    dz2_da1,
    da1_dz1,
    dL_dw1,
    dL_db1,
  }
})

function runOneBackpropUpdate() {
  const g = bp.value
  bpW1.value = Number((bpW1.value - bpEta.value * g.dL_dw1).toFixed(4))
  bpB1.value = Number((bpB1.value - bpEta.value * g.dL_db1).toFixed(4))
  bpW2.value = Number((bpW2.value - bpEta.value * g.dL_dw2).toFixed(4))
  bpB2.value = Number((bpB2.value - bpEta.value * g.dL_db2).toFixed(4))
}

function resetBackprop() {
  bpX.value = 1.5
  bpTarget.value = 0.85
  bpW1.value = 0.4
  bpB1.value = 0.1
  bpW2.value = -0.7
  bpB2.value = 0.2
}

const bpStepsMeta = [
  { id: 1, title: '1. Прямий прохід' },
  { id: 2, title: '2. Помилка L' },
  { id: 3, title: '3. Похідна ∂L/∂w₂' },
  { id: 4, title: '4. Chain Rule ∂L/∂w₁' },
]
</script>

<template>
  <div class="space-y-5">
    <!-- Block A: 1D Synchronized L(w) / L'(w) + 2D Contour & Gradient Field -->
    <div v-if="props.section !== 'backprop'" class="grid grid-cols-1 gap-4 lg:grid-cols-12">
      <!-- 1D Dual Synchronized Plot -->
      <UiCard class="p-5 lg:col-span-6 space-y-3">
        <div>
          <h2 class="text-base font-semibold text-zinc-100">Локальні екстремуми: графік L(w) та похідної L'(w)</h2>
          <p class="text-xs text-zinc-400">
            У точках мінімумів та максимумів похідна <MathFormula tex="L'(w) = 0" />, а крок <MathFormula tex="-\eta L'(w)" /> веде вниз по схилу
          </p>
        </div>

        <div class="rounded-xl border border-zinc-800 bg-[#050608] p-2 space-y-1">
          <!-- Top: L(w) -->
          <svg :viewBox="`0 0 ${S1_W} ${S1_H_TOP}`" class="w-full h-auto">
            <text x="12" y="16" class="fill-sky-400 font-mono text-[11px] font-semibold">L(w)</text>
            <!-- Critical lines -->
            <line
              v-for="(cp, idx) in criticalPoints1D"
              :key="`cp-top-${idx}`"
              :x1="mapW1D(cp)"
              y1="6"
              :x2="mapW1D(cp)"
              :y2="S1_H_TOP - 4"
              stroke="#52525b"
              stroke-dasharray="4 3"
            />
            <path :d="pathL1D" fill="none" stroke="#38bdf8" stroke-width="2.5" />
            <!-- Step arrow -->
            <line
              :x1="mapW1D(w1D)"
              :y1="mapL1D(loss1D(w1D))"
              :x2="mapW1D(Math.max(W1_MIN, Math.min(W1_MAX, w1D - eta1D * deriv1D(w1D))))"
              :y2="mapL1D(loss1D(w1D))"
              stroke="#f59e0b"
              stroke-width="2.5"
            />
            <circle
              :cx="mapW1D(w1D)"
              :cy="mapL1D(loss1D(w1D))"
              r="6"
              fill="#22c55e"
              stroke="#ffffff"
              stroke-width="2"
            />
          </svg>

          <!-- Bottom: L'(w) -->
          <svg :viewBox="`0 0 ${S1_W} ${S1_H_BOT}`" class="w-full h-auto border-t border-zinc-800/80 pt-1">
            <text x="12" y="16" class="fill-amber-400 font-mono text-[11px] font-semibold">L'(w)</text>
            <!-- Zero line -->
            <line :x1="mapW1D(W1_MIN)" :y1="mapD1D(0)" :x2="mapW1D(W1_MAX)" :y2="mapD1D(0)" stroke="#52525b" stroke-width="1" />
            <!-- Critical lines & intersection dots -->
            <g v-for="(cp, idx) in criticalPoints1D" :key="`cp-bot-${idx}`">
              <line :x1="mapW1D(cp)" y1="4" :x2="mapW1D(cp)" :y2="S1_H_BOT - 14" stroke="#52525b" stroke-dasharray="4 3" />
              <circle :cx="mapW1D(cp)" :cy="mapD1D(0)" r="4" fill="#09090b" stroke="#a1a1aa" stroke-width="1.5" />
            </g>
            <path :d="pathD1D" fill="none" stroke="#f59e0b" stroke-width="2.3" />
            <circle
              :cx="mapW1D(w1D)"
              :cy="mapD1D(Math.max(-6, Math.min(6, deriv1D(w1D))))"
              r="5.5"
              fill="#f59e0b"
              stroke="#ffffff"
              stroke-width="1.8"
            />
            <g v-for="wt in [-3, -2, -1, 0, 1, 2, 3]" :key="`wt-${wt}`">
              <text :x="mapW1D(wt)" :y="S1_H_BOT - 3" text-anchor="middle" class="fill-zinc-500 font-mono text-[10px]">
                {{ wt }}
              </text>
            </g>
          </svg>
        </div>

        <div class="grid grid-cols-1 gap-3 sm:grid-cols-12 items-center">
          <div class="sm:col-span-7 space-y-2">
            <UiSlider v-model="w1D" :min="-2.8" :max="3.3" :step="0.05" label="Поточна вага w" :value-display="w1D.toFixed(2)" />
            <UiSlider v-model="eta1D" :min="0.05" :max="0.5" :step="0.02" label="Learning rate η" :value-display="eta1D.toFixed(2)" />
          </div>
          <div class="sm:col-span-5 flex flex-col gap-2">
            <UiButton size="sm" @click="step1D">
              <StepForward class="h-3.5 w-3.5" />
              Крок w − η·L'(w)
            </UiButton>
            <div class="flex gap-1.5">
              <UiButton size="sm" variant="secondary" class="flex-1 text-xs" @click="w1D = -2.4">Ліворуч</UiButton>
              <UiButton size="sm" variant="secondary" class="flex-1 text-xs" @click="w1D = 0.5">Сідло/макс</UiButton>
            </div>
          </div>
        </div>
      </UiCard>

      <!-- 2D Contour Map & -∇L Vector Field -->
      <UiCard class="p-5 lg:col-span-6 space-y-3">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 class="text-base font-semibold text-zinc-100">2D Поверхня втрат L(w₁, w₂) та антиградієнт −∇L</h2>
            <p class="text-xs text-zinc-400">Клацніть на будь-яку точку карти, щоб запустити кульку градієнтного спуску</p>
          </div>
          <UiBadge variant="outline">Стрілки: −∇L(W)</UiBadge>
        </div>

        <div class="grid grid-cols-1 gap-4 sm:grid-cols-12 items-center">
          <div class="sm:col-span-7">
            <canvas
              ref="canvas2DRef"
              width="320"
              height="320"
              class="w-full max-w-[320px] mx-auto aspect-square rounded-xl border border-zinc-700 cursor-crosshair"
              @click="onCanvas2DClick"
            />
          </div>
          <div class="sm:col-span-5 space-y-3 text-xs">
            <div class="rounded-lg border border-zinc-800 bg-zinc-950 p-3 space-y-1.5 font-mono">
              <div class="text-zinc-400">Координати:</div>
              <div class="text-zinc-100">w₁ = {{ pos2D.w1.toFixed(3) }}, w₂ = {{ pos2D.w2.toFixed(3) }}</div>
              <div class="text-zinc-400 pt-1">Втрати:</div>
              <div class="text-emerald-400 font-bold">L(W) = {{ currentLoss2D.toFixed(4) }}</div>
              <div class="text-zinc-400 pt-1">Градієнт ∇L:</div>
              <div class="text-amber-300">
                ({{ currentGrad2D[0].toFixed(2) }}, {{ currentGrad2D[1].toFixed(2) }})
              </div>
            </div>

            <UiSlider v-model="eta2D" :min="0.03" :max="0.3" :step="0.01" label="Крок η" :value-display="eta2D.toFixed(2)" />

            <div class="flex flex-wrap gap-2">
              <UiButton size="sm" @click="togglePlay2D">
                <component :is="isPlaying2D ? Pause : Play" class="h-3.5 w-3.5" />
                {{ isPlaying2D ? 'Пауза' : 'Спуск' }}
              </UiButton>
              <UiButton size="sm" variant="secondary" @click="step2D">
                <StepForward class="h-3.5 w-3.5" />
              </UiButton>
              <UiButton size="sm" variant="outline" @click="reset2D(-0.2, 1.9)">
                <RotateCcw class="h-3.5 w-3.5" />
              </UiButton>
            </div>

            <p class="text-[11px] text-zinc-400 leading-relaxed">
              Стартуючи у різних чвертях карти, кулька потрапляє у різні локальні мінімуми або в найглибший глобальний (знизу ліворуч).
            </p>
          </div>
        </div>
      </UiCard>
    </div>

    <!-- Block B: Interactive Backpropagation (Chain Rule) -->
    <UiCard v-if="props.section !== 'gradient'" class="p-5 space-y-4">
      <div class="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 class="text-base font-semibold text-zinc-100">Зворотне поширення помилки (Backpropagation) = Chain Rule</h2>
          <p class="text-xs text-zinc-400">
            Простежте крок за кроком, як помилка з виходу повертається до першої ваги <MathFormula tex="w_1" /> через похідну складеної функції
          </p>
        </div>
        <div class="flex items-center gap-2">
          <UiButton size="sm" @click="runOneBackpropUpdate">
            <StepForward class="h-3.5 w-3.5" />
            Виконати 1 крок навчання
          </UiButton>
          <UiButton size="sm" variant="outline" @click="resetBackprop">
            <RotateCcw class="h-3.5 w-3.5" />
            Скинути
          </UiButton>
        </div>
      </div>

      <!-- Sliders for small 2-layer network -->
      <div class="grid grid-cols-2 gap-4 sm:grid-cols-5 rounded-xl border border-zinc-800 bg-zinc-950/70 p-3.5">
        <UiSlider v-model="bpX" :min="-2" :max="2" :step="0.1" label="Вхід x" :value-display="bpX.toFixed(1)" />
        <UiSlider v-model="bpTarget" :min="0.05" :max="0.95" :step="0.05" label="Ціль y" :value-display="bpTarget.toFixed(2)" />
        <UiSlider v-model="bpW1" :min="-3" :max="3" :step="0.05" label="Вага w₁" :value-display="bpW1.toFixed(2)" />
        <UiSlider v-model="bpW2" :min="-3" :max="3" :step="0.05" label="Вага w₂" :value-display="bpW2.toFixed(2)" />
        <UiSlider v-model="bpEta" :min="0.1" :max="2" :step="0.1" label="Learning rate η" :value-display="bpEta.toFixed(1)" />
      </div>

      <!-- Chain stepper tabs -->
      <div class="flex flex-wrap gap-2">
        <UiButton
          v-for="st in bpStepsMeta"
          :key="st.id"
          size="sm"
          :variant="activeStep === st.id ? 'default' : 'secondary'"
          @click="activeStep = st.id"
        >
          {{ st.title }}
        </UiButton>
      </div>

      <!-- Computation graph & live Chain Rule breakdown -->
      <div class="grid grid-cols-1 gap-4 lg:grid-cols-12">
        <!-- Left: Flow boxes -->
        <div class="lg:col-span-6 rounded-xl border border-zinc-800 bg-zinc-950 p-4 space-y-3 text-xs font-mono">
          <div class="text-zinc-400 font-sans font-semibold">Ланцюг обчислень (суперпозиція функцій):</div>
          <div class="grid grid-cols-2 gap-2.5 sm:grid-cols-3">
            <div
              class="rounded-lg border p-2.5"
              :class="activeStep === 1 ? 'border-emerald-500 bg-emerald-500/10' : 'border-zinc-800 bg-zinc-900/60'"
            >
              <div class="text-zinc-400">z₁ = w₁x + b₁</div>
              <div class="text-sm font-bold text-zinc-100">{{ bp.z1.toFixed(3) }}</div>
            </div>
            <div
              class="rounded-lg border p-2.5"
              :class="activeStep === 1 ? 'border-emerald-500 bg-emerald-500/10' : 'border-zinc-800 bg-zinc-900/60'"
            >
              <div class="text-zinc-400">a₁ = σ(z₁)</div>
              <div class="text-sm font-bold text-zinc-100">{{ bp.a1.toFixed(3) }}</div>
            </div>
            <div
              class="rounded-lg border p-2.5"
              :class="activeStep === 1 ? 'border-emerald-500 bg-emerald-500/10' : 'border-zinc-800 bg-zinc-900/60'"
            >
              <div class="text-zinc-400">z₂ = w₂a₁ + b₂</div>
              <div class="text-sm font-bold text-zinc-100">{{ bp.z2.toFixed(3) }}</div>
            </div>
            <div
              class="rounded-lg border p-2.5"
              :class="activeStep === 1 ? 'border-emerald-500 bg-emerald-500/10' : 'border-zinc-800 bg-zinc-900/60'"
            >
              <div class="text-zinc-400">ŷ = σ(z₂)</div>
              <div class="text-sm font-bold text-emerald-300">{{ bp.yHat.toFixed(4) }}</div>
            </div>
            <div
              class="rounded-lg border p-2.5 sm:col-span-2"
              :class="activeStep === 2 ? 'border-amber-500 bg-amber-500/10' : 'border-zinc-800 bg-zinc-900/60'"
            >
              <div class="text-zinc-400">Loss L = (ŷ − y)² (ціль y = {{ bpTarget.toFixed(2) }})</div>
              <div class="text-sm font-bold text-amber-300">{{ bp.loss.toFixed(5) }}</div>
            </div>
          </div>
        </div>

        <!-- Right: Chain rule formula + exact numerical factors -->
        <div class="lg:col-span-6 rounded-xl border border-zinc-800 bg-zinc-950 p-4 space-y-3 text-xs">
          <div class="font-semibold text-zinc-200">Ланцюгове правило (Chain Rule) для градієнтів:</div>

          <div
            class="rounded-lg border p-2.5 transition-colors"
            :class="activeStep === 3 ? 'border-emerald-500/60 bg-emerald-500/5' : 'border-zinc-800'"
          >
            <MathFormula
              tex="\frac{\partial L}{\partial w_2} = \frac{\partial L}{\partial \hat{y}} \cdot \frac{\partial \hat{y}}{\partial z_2} \cdot \frac{\partial z_2}{\partial w_2}"
              :display-mode="true"
            />
            <div class="font-mono text-center text-zinc-300">
              = ({{ bp.dL_dyHat.toFixed(3) }}) · ({{ bp.dyHat_dz2.toFixed(3) }}) · ({{ bp.a1.toFixed(3) }})
              = <strong class="text-emerald-400">{{ bp.dL_dw2.toFixed(4) }}</strong>
            </div>
          </div>

          <div
            class="rounded-lg border p-2.5 transition-colors"
            :class="activeStep === 4 ? 'border-emerald-500/60 bg-emerald-500/5' : 'border-zinc-800'"
          >
            <MathFormula
              tex="\frac{\partial L}{\partial w_1} = \frac{\partial L}{\partial \hat{y}} \cdot \frac{\partial \hat{y}}{\partial z_2} \cdot \frac{\partial z_2}{\partial a_1} \cdot \frac{\partial a_1}{\partial z_1} \cdot \frac{\partial z_1}{\partial w_1}"
              :display-mode="true"
            />
            <div class="font-mono text-center text-zinc-300">
              = ({{ bp.dL_dyHat.toFixed(2) }}) · ({{ bp.dyHat_dz2.toFixed(2) }}) · ({{ bp.dz2_da1.toFixed(2) }}) · ({{ bp.da1_dz1.toFixed(2) }}) · ({{ bpX.toFixed(1) }})
              = <strong class="text-amber-300">{{ bp.dL_dw1.toFixed(4) }}</strong>
            </div>
          </div>
        </div>
      </div>
    </UiCard>
  </div>
</template>
