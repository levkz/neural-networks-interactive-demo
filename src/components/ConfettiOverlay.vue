<script setup lang="ts">
import { onMounted, onUnmounted, ref, watch } from 'vue'

const props = defineProps<{
  trigger: number
}>()

interface Particle {
  x: number
  y: number
  vx: number
  vy: number
  w: number
  h: number
  color: string
  shape: 'rect' | 'circle'
  rotation: number
  vr: number
  tilt: number
  vtilt: number
  swayPhase: number
  swayFreq: number
}

const COLORS = [
  '#22c55e',
  '#ef4444',
  '#3b82f6',
  '#facc15',
  '#ec4899',
  '#a855f7',
  '#06b6d4',
  '#fb923c',
  '#ffffff',
]

const canvasRef = ref<HTMLCanvasElement | null>(null)
const isRunning = ref(false)
let particles: Particle[] = []
let rafId: number | null = null
let elapsed = 0
let lastTs = 0

function resizeCanvas() {
  const canvas = canvasRef.value
  if (!canvas) return
  const dpr = window.devicePixelRatio || 1
  const w = window.innerWidth
  const h = window.innerHeight
  if (canvas.width !== Math.floor(w * dpr) || canvas.height !== Math.floor(h * dpr)) {
    canvas.width = Math.floor(w * dpr)
    canvas.height = Math.floor(h * dpr)
  }
}

function spawnBurst() {
  const w = window.innerWidth
  const h = window.innerHeight
  const count = 170
  const origins = [
    { x: w * 0.5, y: h * 0.58, spreadX: 16, baseVy: -11.5 },
    { x: w * 0.16, y: h * 0.72, spreadX: 11, baseVy: -12.5 },
    { x: w * 0.84, y: h * 0.72, spreadX: 11, baseVy: -12.5 },
  ]

  for (let i = 0; i < count; i++) {
    const origin = origins[i % origins.length]
    const angleBias =
      origin.x < w * 0.3 ? 0.35 : origin.x > w * 0.7 ? -0.35 : 0
    const vx = (Math.random() - 0.5 + angleBias) * origin.spreadX
    const vy = origin.baseVy - Math.random() * 6.5

    particles.push({
      x: origin.x + (Math.random() - 0.5) * 80,
      y: origin.y + (Math.random() - 0.5) * 40,
      vx,
      vy,
      w: 7 + Math.random() * 6,
      h: 4 + Math.random() * 4,
      color: COLORS[Math.floor(Math.random() * COLORS.length)],
      shape: Math.random() < 0.2 ? 'circle' : 'rect',
      rotation: Math.random() * Math.PI * 2,
      vr: (Math.random() - 0.5) * 0.16,
      tilt: Math.random() * Math.PI * 2,
      vtilt: 0.06 + Math.random() * 0.09,
      swayPhase: Math.random() * Math.PI * 2,
      swayFreq: 1.8 + Math.random() * 1.8,
    })
  }
}

function tick(ts: number) {
  const canvas = canvasRef.value
  if (!canvas) {
    rafId = null
    isRunning.value = false
    return
  }
  resizeCanvas()
  const ctx = canvas.getContext('2d')
  if (!ctx) return

  const dt = lastTs > 0 ? Math.min(2.2, (ts - lastTs) / 16.667) : 1
  lastTs = ts
  elapsed += dt * 0.0167

  const dpr = window.devicePixelRatio || 1
  const vw = window.innerWidth
  const vh = window.innerHeight

  ctx.save()
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
  ctx.clearRect(0, 0, vw, vh)

  const remaining: Particle[] = []
  for (let i = 0; i < particles.length; i++) {
    const p = particles[i]

    // Gentle air drag + slow gravity so particles float gracefully off screen
    p.vx *= Math.pow(0.985, dt)
    p.vy = Math.min(2.6, p.vy + 0.14 * dt)
    p.x += (p.vx + Math.sin(elapsed * p.swayFreq + p.swayPhase) * 0.55) * dt
    p.y += p.vy * dt
    p.rotation += p.vr * dt
    p.tilt += p.vtilt * dt

    if (p.y > vh + 36) continue
    remaining.push(p)

    ctx.save()
    ctx.translate(p.x, p.y)
    ctx.rotate(p.rotation)
    ctx.scale(1, Math.cos(p.tilt))
    ctx.fillStyle = p.color

    if (p.shape === 'circle') {
      ctx.beginPath()
      ctx.arc(0, 0, p.w * 0.42, 0, Math.PI * 2)
      ctx.fill()
    } else {
      ctx.fillRect(-p.w / 2, -p.h / 2, p.w, p.h)
    }
    ctx.restore()
  }

  ctx.restore()
  particles = remaining

  if (particles.length > 0) {
    rafId = window.requestAnimationFrame(tick)
  } else {
    rafId = null
    lastTs = 0
    isRunning.value = false
    ctx.setTransform(1, 0, 0, 1, 0, 0)
    ctx.clearRect(0, 0, canvas.width, canvas.height)
  }
}

function startBurst() {
  spawnBurst()
  if (!isRunning.value) {
    isRunning.value = true
    lastTs = 0
    rafId = window.requestAnimationFrame(tick)
  }
}

watch(
  () => props.trigger,
  (val, prev) => {
    if (val > 0 && val !== prev) {
      startBurst()
    }
  }
)

onMounted(() => {
  window.addEventListener('resize', resizeCanvas)
  if (props.trigger > 0) {
    startBurst()
  }
})

onUnmounted(() => {
  window.removeEventListener('resize', resizeCanvas)
  if (rafId !== null) {
    window.cancelAnimationFrame(rafId)
    rafId = null
  }
  particles = []
})
</script>

<template>
  <Teleport to="body">
    <canvas
      ref="canvasRef"
      class="pointer-events-none fixed inset-0 z-50 h-screen w-screen"
      aria-hidden="true"
    />
  </Teleport>
</template>
