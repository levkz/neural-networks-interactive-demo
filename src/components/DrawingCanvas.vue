<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { Eraser, Pen, Trash2 } from 'lucide-vue-next'
import UiButton from '@/components/ui/UiButton.vue'
import UiSlider from '@/components/ui/UiSlider.vue'

const emit = defineEmits<{
  change: [canvas: HTMLCanvasElement]
}>()

const canvasRef = ref<HTMLCanvasElement | null>(null)
const isDrawing = ref(false)
const tool = ref<'pen' | 'eraser'>('pen')
const brushSize = ref(18)
let lastPos: { x: number; y: number } | null = null

function clear() {
  const canvas = canvasRef.value
  if (!canvas) return
  const ctx = canvas.getContext('2d')!
  ctx.fillStyle = '#ffffff'
  ctx.fillRect(0, 0, canvas.width, canvas.height)
  emit('change', canvas)
}

/**
 * Draws a 28x28 normalized MNIST sample [0..1] onto the white whiteboard (as black ink on white).
 */
function loadPixels(pixels: number[]) {
  const canvas = canvasRef.value
  if (!canvas) return
  const ctx = canvas.getContext('2d')!
  ctx.fillStyle = '#ffffff'
  ctx.fillRect(0, 0, canvas.width, canvas.height)

  const tmp = document.createElement('canvas')
  tmp.width = 28
  tmp.height = 28
  const tctx = tmp.getContext('2d')!
  const img = tctx.createImageData(28, 28)
  for (let i = 0; i < 784; i++) {
    const gray = Math.round((1 - Math.max(0, Math.min(1, pixels[i] ?? 0))) * 255)
    img.data[i * 4] = gray
    img.data[i * 4 + 1] = gray
    img.data[i * 4 + 2] = gray
    img.data[i * 4 + 3] = 255
  }
  tctx.putImageData(img, 0, 0)

  ctx.save()
  ctx.imageSmoothingEnabled = true
  ctx.imageSmoothingQuality = 'high'
  ctx.drawImage(tmp, 0, 0, 28, 28, 0, 0, canvas.width, canvas.height)
  ctx.restore()

  emit('change', canvas)
}

function getCoords(e: PointerEvent): { x: number; y: number } {
  const canvas = canvasRef.value!
  const rect = canvas.getBoundingClientRect()
  const scaleX = canvas.width / rect.width
  const scaleY = canvas.height / rect.height
  return {
    x: (e.clientX - rect.left) * scaleX,
    y: (e.clientY - rect.top) * scaleY,
  }
}

function onPointerDown(e: PointerEvent) {
  const canvas = canvasRef.value
  if (!canvas) return
  canvas.setPointerCapture(e.pointerId)
  isDrawing.value = true
  lastPos = getCoords(e)
  drawDot(lastPos.x, lastPos.y)
}

function onPointerMove(e: PointerEvent) {
  if (!isDrawing.value || !lastPos) return
  const pos = getCoords(e)
  drawLine(lastPos.x, lastPos.y, pos.x, pos.y)
  lastPos = pos
}

function onPointerUp(e: PointerEvent) {
  if (!isDrawing.value) return
  isDrawing.value = false
  lastPos = null
  const canvas = canvasRef.value
  if (canvas?.hasPointerCapture(e.pointerId)) {
    canvas.releasePointerCapture(e.pointerId)
  }
}

function drawDot(x: number, y: number) {
  const canvas = canvasRef.value
  if (!canvas) return
  const ctx = canvas.getContext('2d')!
  ctx.fillStyle = tool.value === 'pen' ? '#000000' : '#ffffff'
  ctx.beginPath()
  ctx.arc(x, y, (tool.value === 'eraser' ? brushSize.value * 1.4 : brushSize.value) / 2, 0, Math.PI * 2)
  ctx.fill()
  emit('change', canvas)
}

function drawLine(x1: number, y1: number, x2: number, y2: number) {
  const canvas = canvasRef.value
  if (!canvas) return
  const ctx = canvas.getContext('2d')!
  ctx.strokeStyle = tool.value === 'pen' ? '#000000' : '#ffffff'
  ctx.lineWidth = tool.value === 'eraser' ? brushSize.value * 1.4 : brushSize.value
  ctx.lineCap = 'round'
  ctx.lineJoin = 'round'
  ctx.beginPath()
  ctx.moveTo(x1, y1)
  ctx.lineTo(x2, y2)
  ctx.stroke()
  emit('change', canvas)
}

onMounted(() => {
  clear()
})

defineExpose({ clear, loadPixels, canvasRef })
</script>

<template>
  <div class="space-y-3">
    <div class="flex flex-wrap items-center justify-between gap-2">
      <div class="flex items-center gap-1.5">
        <UiButton
          size="sm"
          :variant="tool === 'pen' ? 'default' : 'secondary'"
          @click="tool = 'pen'"
        >
          <Pen class="h-3.5 w-3.5" />
          Перо
        </UiButton>
        <UiButton
          size="sm"
          :variant="tool === 'eraser' ? 'default' : 'secondary'"
          @click="tool = 'eraser'"
        >
          <Eraser class="h-3.5 w-3.5" />
          Гумка
        </UiButton>
      </div>
      <UiButton size="sm" variant="destructive" @click="clear">
        <Trash2 class="h-3.5 w-3.5" />
        Очистити
      </UiButton>
    </div>

    <div class="relative mx-auto aspect-square w-full max-w-[280px] overflow-hidden rounded-xl border-2 border-zinc-700 bg-white shadow-inner">
      <canvas
        ref="canvasRef"
        width="280"
        height="280"
        class="h-full w-full touch-none cursor-crosshair"
        @pointerdown="onPointerDown"
        @pointermove="onPointerMove"
        @pointerup="onPointerUp"
        @pointercancel="onPointerUp"
      />
    </div>

    <UiSlider
      v-model="brushSize"
      :min="8"
      :max="30"
      :step="1"
      label="Товщина пензля"
      :value-display="`${brushSize} px`"
    />
  </div>
</template>
