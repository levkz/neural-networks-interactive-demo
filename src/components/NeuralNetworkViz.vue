<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'
import { X } from 'lucide-vue-next'
import { activationToFill, activationToTextColor, clamp, weightToColor } from '@/lib/colors'

export interface NodeSelectPayload {
  layerIdx: number
  nodeIdx: number
  activation: number
  bias?: number
}

export interface EdgeSelectPayload {
  layerIdx: number
  fromIdx: number
  toIdx: number
  weight: number
}

export interface WeightUpdatePayload {
  layerIdx: number
  fromIdx: number
  toIdx: number
  value: number
}

export interface BiasUpdatePayload {
  layerIdx: number
  nodeIdx: number
  value: number
}

const props = withDefaults(
  defineProps<{
    layerNames: string[]
    activations: number[][]
    weights: number[][][] // weights[layerIdx][toIdx][fromIdx]
    biases?: number[][]
    nodeLabels?: Array<string[] | undefined>
    activationRanges?: Array<[number, number] | undefined>
    maxVisiblePerLayer?: number[]
    maxWeightScale?: number
    showNumericValues?: boolean
    highlightMaxOutput?: boolean
    height?: number
    editable?: boolean
    weightRange?: [number, number]
    biasRange?: [number, number]
    editStep?: number
    celebrate?: boolean
  }>(),
  {
    maxWeightScale: 1.5,
    showNumericValues: false,
    highlightMaxOutput: false,
    height: 440,
    editable: false,
    weightRange: () => [-5, 5],
    biasRange: () => [-5, 5],
    editStep: 0.1,
    celebrate: false,
  }
)

const emit = defineEmits<{
  'select-node': [payload: NodeSelectPayload]
  'hover-node': [payload: NodeSelectPayload | null]
  'select-edge': [payload: EdgeSelectPayload]
  'update-weight': [payload: WeightUpdatePayload]
  'update-bias': [payload: BiasUpdatePayload]
}>()

const VIEW_W = 960
const PAD_X = 95
const PAD_TOP = 46
const PAD_BOTTOM = 36

const containerRef = ref<HTMLDivElement | null>(null)
const canvasRef = ref<HTMLCanvasElement | null>(null)
const hoveredNode = ref<{ layerIdx: number; nodeIdx: number } | null>(null)
const hoveredEdge = ref<{ layerIdx: number; fromIdx: number; toIdx: number } | null>(null)
const hoveredBias = ref<{ layerIdx: number; nodeIdx: number } | null>(null)

type ActiveEditTarget =
  | { kind: 'weight'; layerIdx: number; fromIdx: number; toIdx: number; anchorX: number; anchorY: number }
  | { kind: 'bias'; layerIdx: number; nodeIdx: number; anchorX: number; anchorY: number }

const activeEdit = ref<ActiveEditTarget | null>(null)
const isScrubbing = ref(false)
const celebrateTime = ref(0)
let celebrateRafId: number | null = null
let celebrateStartTs = 0

function startCelebrateLoop() {
  if (celebrateRafId !== null) return
  celebrateStartTs = 0
  const loop = (ts: number) => {
    if (!props.celebrate) {
      celebrateRafId = null
      return
    }
    if (celebrateStartTs === 0) celebrateStartTs = ts
    celebrateTime.value = (ts - celebrateStartTs) / 1000
    celebrateRafId = window.requestAnimationFrame(loop)
  }
  celebrateRafId = window.requestAnimationFrame(loop)
}

function stopCelebrateLoop() {
  if (celebrateRafId !== null) {
    window.cancelAnimationFrame(celebrateRafId)
    celebrateRafId = null
  }
  celebrateTime.value = 0
}

watch(
  () => props.celebrate,
  (active) => {
    if (active) startCelebrateLoop()
    else stopCelebrateLoop()
  },
  { immediate: true }
)

interface VisibleNode {
  layerIdx: number
  nodeIdx: number
  x: number
  y: number
  r: number
  value: number
  bias?: number
  fill: string
  textColor: string
  label?: string
  isWinning: boolean
}

interface VisibleEdge {
  layerIdx: number
  fromIdx: number
  toIdx: number
  x1: number
  y1: number
  x2: number
  y2: number
  weight: number
  color: string
  strokeWidth: number
  labelX: number
  labelY: number
}

const winningOutputIdx = computed(() => {
  if (!props.highlightMaxOutput || props.activations.length === 0) return -1
  const out = props.activations[props.activations.length - 1]
  if (!out || out.length === 0) return -1
  let bestIdx = 0
  for (let i = 1; i < out.length; i++) {
    if (out[i] > out[bestIdx]) bestIdx = i
  }
  return bestIdx
})

const layerMeta = computed(() => {
  const numLayers = props.activations.length
  const usableW = VIEW_W - PAD_X * 2
  const usableH = props.height - PAD_TOP - PAD_BOTTOM

  return props.activations.map((acts, l) => {
    const x = numLayers > 1 ? PAD_X + (l * usableW) / (numLayers - 1) : VIEW_W / 2
    const total = acts.length
    const maxVis = props.maxVisiblePerLayer?.[l]
    const truncated = typeof maxVis === 'number' && total > maxVis
    const visCount = truncated ? maxVis : total

    const indices: number[] = []
    if (truncated) {
      for (let k = 0; k < visCount; k++) {
        indices.push(Math.min(total - 1, Math.floor(((k + 0.5) * total) / visCount)))
      }
    } else {
      for (let k = 0; k < total; k++) indices.push(k)
    }

    let r = 18
    if (visCount >= 28) r = 5.5
    else if (visCount >= 16) r = 8.5
    else if (visCount >= 8) r = 15
    else if (visCount >= 4) r = 20
    else r = 24

    const [rMin, rMax] = props.activationRanges?.[l] ?? [0, 1]

    const nodes: VisibleNode[] = indices.map((nodeIdx, posIdx) => {
      const baseY =
        visCount === 1
          ? PAD_TOP + usableH / 2
          : PAD_TOP + (posIdx * usableH) / (visCount - 1)
      let nx = x
      let ny = baseY
      if (props.celebrate && !isScrubbing.value) {
        const phase = nodeIdx * 0.65 + l * 1.4
        nx += Math.sin(celebrateTime.value * 2.6 + phase) * 9
        ny += Math.sin(celebrateTime.value * 2.6 + phase + Math.PI / 5) * 7
      }
      const val = acts[nodeIdx] ?? 0
      const isLast = l === numLayers - 1
      return {
        layerIdx: l,
        nodeIdx,
        x: nx,
        y: ny,
        r,
        value: val,
        bias: l > 0 ? props.biases?.[l - 1]?.[nodeIdx] : undefined,
        fill: activationToFill(val, rMin, rMax),
        textColor: activationToTextColor(val, rMin, rMax),
        label: props.nodeLabels?.[l]?.[nodeIdx],
        isWinning: isLast && nodeIdx === winningOutputIdx.value,
      }
    })

    return {
      layerIdx: l,
      name: props.layerNames[l] ?? `Шар ${l}`,
      totalCount: total,
      truncated,
      x,
      nodes,
    }
  })
})

const visibleEdges = computed<VisibleEdge[]>(() => {
  const edges: VisibleEdge[] = []
  const layers = layerMeta.value

  for (let l = 0; l < layers.length - 1; l++) {
    const fromNodes = layers[l].nodes
    const toNodes = layers[l + 1].nodes
    const wMatrix = props.weights[l]
    if (!wMatrix) continue

    for (let fi = 0; fi < fromNodes.length; fi++) {
      const fn = fromNodes[fi]
      for (let ti = 0; ti < toNodes.length; ti++) {
        const tn = toNodes[ti]
        const w = wMatrix[tn.nodeIdx]?.[fn.nodeIdx] ?? 0
        const norm = Math.min(1, Math.abs(w) / (props.maxWeightScale || 1))

        // Place crossing edge pills clearly separated without overlap
        let t = 0.5
        if (fromNodes.length === 2 && toNodes.length > 2) {
          t = fi === 0 ? 0.3 : 0.58
        } else if (fromNodes.length > 2 && toNodes.length === 1) {
          t = 0.35
        } else if (fromNodes.length > 1 && toNodes.length > 1) {
          t = (fi + ti) % 2 === 0 ? 0.32 : 0.66
        }

        const edgeColor = props.celebrate
          ? `hsl(${(((celebrateTime.value * 115 + fi * 34 + ti * 45 + l * 90) % 360 + 360) % 360).toFixed(1)}, 92%, 58%)`
          : weightToColor(w, props.maxWeightScale)

        edges.push({
          layerIdx: l,
          fromIdx: fn.nodeIdx,
          toIdx: tn.nodeIdx,
          x1: fn.x,
          y1: fn.y,
          x2: tn.x,
          y2: tn.y,
          weight: w,
          color: edgeColor,
          strokeWidth: 0.8 + norm * 2.6,
          labelX: fn.x + (tn.x - fn.x) * t,
          labelY: fn.y + (tn.y - fn.y) * t,
        })
      }
    }
  }
  return edges
})

const useCanvasForEdges = computed(() => visibleEdges.value.length > 150)

function drawEdgesOnCanvas() {
  const canvas = canvasRef.value
  if (!canvas || !useCanvasForEdges.value) return
  const ctx = canvas.getContext('2d')
  if (!ctx) return

  const dpr = window.devicePixelRatio || 1
  const targetW = VIEW_W * dpr
  const targetH = props.height * dpr
  if (canvas.width !== targetW || canvas.height !== targetH) {
    canvas.width = targetW
    canvas.height = targetH
  }

  ctx.save()
  ctx.scale(dpr, dpr)
  ctx.clearRect(0, 0, VIEW_W, props.height)

  const hNode = hoveredNode.value
  const edges = visibleEdges.value

  for (let i = 0; i < edges.length; i++) {
    const e = edges[i]
    const isConnectedToHover =
      hNode !== null &&
      ((hNode.layerIdx === e.layerIdx && hNode.nodeIdx === e.fromIdx) ||
        (hNode.layerIdx === e.layerIdx + 1 && hNode.nodeIdx === e.toIdx))

    const norm = Math.min(1, Math.abs(e.weight) / (props.maxWeightScale || 1))
    ctx.beginPath()
    ctx.moveTo(e.x1, e.y1)
    ctx.lineTo(e.x2, e.y2)
    ctx.strokeStyle = e.color
    if (hNode !== null) {
      ctx.globalAlpha = isConnectedToHover ? 0.95 : 0.08
      ctx.lineWidth = isConnectedToHover ? 1.0 + norm * 2.2 : 0.5
    } else {
      ctx.globalAlpha = 0.18 + norm * 0.67
      ctx.lineWidth = 0.65 + norm * 1.4
    }
    ctx.stroke()
  }

  ctx.restore()
}

watch([visibleEdges, hoveredNode, () => props.height], drawEdgesOnCanvas, { flush: 'post' })

// --- Inline On-Graph Editing (Popover + Drag-to-Scrub + Wheel) ---
function roundTwo(v: number): number {
  return Math.round(v * 100) / 100
}

const activeEditValue = computed(() => {
  const t = activeEdit.value
  if (!t) return 0
  if (t.kind === 'weight') {
    return props.weights[t.layerIdx]?.[t.toIdx]?.[t.fromIdx] ?? 0
  }
  return props.biases?.[t.layerIdx]?.[t.nodeIdx] ?? 0
})

const activeEditRange = computed<[number, number]>(() =>
  activeEdit.value?.kind === 'bias' ? props.biasRange : props.weightRange
)

const activeEditTitle = computed(() => {
  const t = activeEdit.value
  if (!t) return ''
  if (t.kind === 'weight') {
    const fromLbl = props.nodeLabels?.[t.layerIdx]?.[t.fromIdx] ?? `#${t.fromIdx + 1}`
    const toLbl = props.nodeLabels?.[t.layerIdx + 1]?.[t.toIdx] ?? `#${t.toIdx + 1}`
    return `Вага (${fromLbl} → ${toLbl})`
  }
  const nodeLbl = props.nodeLabels?.[t.layerIdx + 1]?.[t.nodeIdx] ?? `нейрон #${t.nodeIdx + 1}`
  return `Зсув b (${nodeLbl})`
})

const popoverStyle = computed(() => {
  const t = activeEdit.value
  if (!t) return {}
  const leftPct = clamp((t.anchorX / VIEW_W) * 100, 14, 86)
  const topRatio = t.anchorY / props.height
  if (topRatio > 0.58) {
    return {
      left: `${leftPct}%`,
      bottom: `${clamp((1 - topRatio) * 100 + 5, 6, 85)}%`,
      transform: 'translateX(-50%)',
    }
  }
  return {
    left: `${leftPct}%`,
    top: `${clamp(topRatio * 100 + 6, 6, 85)}%`,
    transform: 'translateX(-50%)',
  }
})

function emitEditedValue(target: ActiveEditTarget, rawVal: number) {
  const [minV, maxV] = target.kind === 'bias' ? props.biasRange : props.weightRange
  const clamped = roundTwo(clamp(Number.isFinite(rawVal) ? rawVal : 0, minV, maxV))
  if (target.kind === 'weight') {
    emit('update-weight', {
      layerIdx: target.layerIdx,
      fromIdx: target.fromIdx,
      toIdx: target.toIdx,
      value: clamped,
    })
  } else {
    emit('update-bias', {
      layerIdx: target.layerIdx,
      nodeIdx: target.nodeIdx,
      value: clamped,
    })
  }
}

function onPopoverSliderInput(e: Event) {
  if (!activeEdit.value) return
  const val = parseFloat((e.target as HTMLInputElement).value)
  if (!Number.isNaN(val)) emitEditedValue(activeEdit.value, val)
}

function onPopoverNumberInput(e: Event) {
  if (!activeEdit.value) return
  const val = parseFloat((e.target as HTMLInputElement).value)
  if (!Number.isNaN(val)) emitEditedValue(activeEdit.value, val)
}

function nudgePopover(delta: number) {
  if (!activeEdit.value) return
  emitEditedValue(activeEdit.value, activeEditValue.value + delta)
}

function setPopoverZero() {
  if (!activeEdit.value) return
  emitEditedValue(activeEdit.value, 0)
}

function startScrubOrClick(e: PointerEvent, target: ActiveEditTarget, initialVal: number) {
  if (!props.editable) return
  if (e.button !== 0) return
  e.stopPropagation()

  const startX = e.clientX
  const [minV, maxV] = target.kind === 'bias' ? props.biasRange : props.weightRange
  const sensitivity = (maxV - minV) / 220
  let moved = false

  const onMove = (me: PointerEvent) => {
    const dx = me.clientX - startX
    if (!moved && Math.abs(dx) >= 4) {
      moved = true
      isScrubbing.value = true
    }
    if (moved) {
      emitEditedValue(target, initialVal + dx * sensitivity)
    }
  }

  const onUp = () => {
    window.removeEventListener('pointermove', onMove)
    window.removeEventListener('pointerup', onUp)
    window.removeEventListener('pointercancel', onUp)
    if (moved) {
      window.setTimeout(() => {
        isScrubbing.value = false
      }, 30)
    } else {
      const same =
        activeEdit.value &&
        activeEdit.value.kind === target.kind &&
        activeEdit.value.layerIdx === target.layerIdx &&
        (target.kind === 'weight' && activeEdit.value.kind === 'weight'
          ? activeEdit.value.fromIdx === target.fromIdx && activeEdit.value.toIdx === target.toIdx
          : target.kind === 'bias' && activeEdit.value.kind === 'bias'
            ? activeEdit.value.nodeIdx === target.nodeIdx
            : false)
      activeEdit.value = same ? null : target
    }
  }

  window.addEventListener('pointermove', onMove)
  window.addEventListener('pointerup', onUp)
  window.addEventListener('pointercancel', onUp)
}

function onEdgeWheel(e: WheelEvent, edge: VisibleEdge) {
  if (!props.editable) return
  const dir = e.deltaY < 0 ? 1 : -1
  emitEditedValue(
    {
      kind: 'weight',
      layerIdx: edge.layerIdx,
      fromIdx: edge.fromIdx,
      toIdx: edge.toIdx,
      anchorX: edge.labelX,
      anchorY: edge.labelY,
    },
    edge.weight + dir * props.editStep
  )
}

function onBiasWheel(e: WheelEvent, node: VisibleNode) {
  if (!props.editable || node.bias === undefined) return
  const dir = e.deltaY < 0 ? 1 : -1
  emitEditedValue(
    {
      kind: 'bias',
      layerIdx: node.layerIdx - 1,
      nodeIdx: node.nodeIdx,
      anchorX: node.x,
      anchorY: node.y + node.r + 16,
    },
    node.bias + dir * props.editStep
  )
}

function isEdgeActive(edge: VisibleEdge): boolean {
  const t = activeEdit.value
  return (
    t !== null &&
    t.kind === 'weight' &&
    t.layerIdx === edge.layerIdx &&
    t.fromIdx === edge.fromIdx &&
    t.toIdx === edge.toIdx
  )
}

function isBiasActive(node: VisibleNode): boolean {
  const t = activeEdit.value
  return t !== null && t.kind === 'bias' && t.layerIdx === node.layerIdx - 1 && t.nodeIdx === node.nodeIdx
}

function onNodeEnter(node: VisibleNode) {
  hoveredNode.value = { layerIdx: node.layerIdx, nodeIdx: node.nodeIdx }
  emit('hover-node', {
    layerIdx: node.layerIdx,
    nodeIdx: node.nodeIdx,
    activation: node.value,
    bias: node.bias,
  })
}

function onNodeLeave() {
  hoveredNode.value = null
  emit('hover-node', null)
}

function onNodeClick(node: VisibleNode) {
  emit('select-node', {
    layerIdx: node.layerIdx,
    nodeIdx: node.nodeIdx,
    activation: node.value,
    bias: node.bias,
  })
}

function onDocumentPointerDown(e: PointerEvent) {
  if (!activeEdit.value) return
  const target = e.target as Node | null
  if (containerRef.value && target && !containerRef.value.contains(target)) {
    activeEdit.value = null
  }
}

function onDocumentKeyDown(e: KeyboardEvent) {
  if (e.key === 'Escape' && activeEdit.value) {
    activeEdit.value = null
  }
}

onMounted(() => {
  drawEdgesOnCanvas()
  document.addEventListener('pointerdown', onDocumentPointerDown)
  document.addEventListener('keydown', onDocumentKeyDown)
})

onUnmounted(() => {
  stopCelebrateLoop()
  document.removeEventListener('pointerdown', onDocumentPointerDown)
  document.removeEventListener('keydown', onDocumentKeyDown)
})

function formatNum(v: number): string {
  return Math.abs(v) < 0.005 ? '0.00' : v.toFixed(2)
}
</script>

<template>
  <div ref="containerRef" class="w-full select-none">
    <div class="relative w-full">
      <div
        class="relative w-full overflow-hidden rounded-xl border border-zinc-800 bg-[#050608]"
        :style="{ aspectRatio: `${VIEW_W} / ${height}` }"
        @click="activeEdit = null"
      >
        <!-- High-speed canvas edge layer for dense networks (e.g. MNIST) -->
        <canvas
          v-if="useCanvasForEdges"
          ref="canvasRef"
          class="pointer-events-none absolute inset-0 h-full w-full"
        />

        <svg
          :viewBox="`0 0 ${VIEW_W} ${height}`"
          class="relative z-10 h-full w-full"
          preserveAspectRatio="xMidYMid meet"
        >
          <!-- Layer headers -->
          <g v-for="layer in layerMeta" :key="`hdr-${layer.layerIdx}`">
            <text
              :x="layer.x"
              y="20"
              text-anchor="middle"
              class="fill-zinc-200 text-[12px] font-semibold"
            >
              {{ layer.name }}
            </text>
            <text
              :x="layer.x"
              y="34"
              text-anchor="middle"
              class="fill-zinc-500 text-[10px]"
            >
              {{ layer.truncated ? `${layer.totalCount} нейронів (зразок ${layer.nodes.length})` : `${layer.totalCount} нейр.` }}
            </text>
          </g>

          <!-- SVG edges for small/medium networks -->
          <g v-if="!useCanvasForEdges">
            <g
              v-for="(edge, idx) in visibleEdges"
              :key="`edge-${idx}`"
              :class="editable ? 'cursor-ew-resize' : 'cursor-pointer'"
              @mouseenter="hoveredEdge = { layerIdx: edge.layerIdx, fromIdx: edge.fromIdx, toIdx: edge.toIdx }"
              @mouseleave="hoveredEdge = null"
              @pointerdown="
                startScrubOrClick(
                  $event,
                  {
                    kind: 'weight',
                    layerIdx: edge.layerIdx,
                    fromIdx: edge.fromIdx,
                    toIdx: edge.toIdx,
                    anchorX: edge.labelX,
                    anchorY: edge.labelY,
                  },
                  edge.weight
                )
              "
              @wheel.prevent="onEdgeWheel($event, edge)"
              @click.stop="
                emit('select-edge', {
                  layerIdx: edge.layerIdx,
                  fromIdx: edge.fromIdx,
                  toIdx: edge.toIdx,
                  weight: edge.weight,
                })
              "
            >
              <!-- Invisible wider hit target for easy clicking/hovering -->
              <line
                :x1="edge.x1"
                :y1="edge.y1"
                :x2="edge.x2"
                :y2="edge.y2"
                stroke="transparent"
                stroke-width="14"
              />
              <line
                :x1="edge.x1"
                :y1="edge.y1"
                :x2="edge.x2"
                :y2="edge.y2"
                :stroke="edge.color"
                :stroke-width="
                  isEdgeActive(edge) ||
                  (hoveredEdge &&
                    hoveredEdge.layerIdx === edge.layerIdx &&
                    hoveredEdge.fromIdx === edge.fromIdx &&
                    hoveredEdge.toIdx === edge.toIdx)
                    ? edge.strokeWidth + 2.2
                    : edge.strokeWidth
                "
                stroke-linecap="round"
              />
              <g v-if="showNumericValues">
                <rect
                  :x="edge.labelX - 25"
                  :y="edge.labelY - 10.5"
                  width="50"
                  height="21"
                  rx="6"
                  :fill="isEdgeActive(edge) ? '#18181b' : '#09090b'"
                  :stroke="isEdgeActive(edge) ? '#ffffff' : edge.color"
                  :stroke-width="isEdgeActive(edge) ? 2 : 1.4"
                />
                <text
                  :x="edge.labelX"
                  :y="edge.labelY + 3.5"
                  text-anchor="middle"
                  class="fill-zinc-100 font-mono text-[10px] font-semibold"
                >
                  {{ edge.weight >= 0 ? '+' : '' }}{{ edge.weight.toFixed(2) }}
                </text>
              </g>
            </g>
          </g>

          <!-- Neuron nodes (activation black -> white, outline ALWAYS white) -->
          <g v-for="layer in layerMeta" :key="`layer-${layer.layerIdx}`">
            <g
              v-for="node in layer.nodes"
              :key="`node-${node.layerIdx}-${node.nodeIdx}`"
              class="cursor-pointer"
              @mouseenter="onNodeEnter(node)"
              @mouseleave="onNodeLeave"
              @click.stop="
                () => {
                  onNodeClick(node)
                  if (editable && node.bias !== undefined && !isScrubbing) {
                    const target: ActiveEditTarget = {
                      kind: 'bias',
                      layerIdx: node.layerIdx - 1,
                      nodeIdx: node.nodeIdx,
                      anchorX: node.x,
                      anchorY: node.y + node.r + 16,
                    }
                    activeEdit = isBiasActive(node) ? null : target
                  }
                }
              "
            >
              <circle
                v-if="node.isWinning"
                :cx="node.x"
                :cy="node.y"
                :r="node.r + 5"
                fill="none"
                stroke="#22c55e"
                stroke-width="2"
                stroke-dasharray="3 2"
              />
              <circle
                :cx="node.x"
                :cy="node.y"
                :r="node.r"
                :fill="node.fill"
                stroke="#ffffff"
                :stroke-width="
                  isBiasActive(node) ||
                  (hoveredNode?.layerIdx === node.layerIdx && hoveredNode?.nodeIdx === node.nodeIdx)
                    ? 3
                    : node.r < 10
                      ? 1.5
                      : 2
                "
              />

              <!-- Value inside node for small networks -->
              <text
                v-if="showNumericValues && node.r >= 14"
                :x="node.x"
                :y="node.y + 4"
                text-anchor="middle"
                :fill="node.textColor"
                class="pointer-events-none font-mono text-[11px] font-bold"
              >
                {{ formatNum(node.value) }}
              </text>

              <!-- Left / Right node labels -->
              <text
                v-if="node.label && node.layerIdx === 0"
                :x="node.x - node.r - 10"
                :y="node.y + 4"
                text-anchor="end"
                class="fill-zinc-200 font-mono text-[12px] font-semibold"
              >
                {{ node.label }}
              </text>

              <text
                v-if="node.label && node.layerIdx === layerMeta.length - 1"
                :x="node.x + node.r + 10"
                :y="node.y + 4"
                text-anchor="start"
                :class="
                  node.isWinning
                    ? 'fill-emerald-400 font-mono text-[13px] font-bold'
                    : 'fill-zinc-200 font-mono text-[12px] font-semibold'
                "
              >
                {{ node.label }}
                <tspan v-if="highlightMaxOutput" class="fill-zinc-400 text-[10px]">
                  ({{ (node.value * 100).toFixed(0) }}%)
                </tspan>
              </text>

              <!-- Editable bias pill under hidden/output nodes -->
              <g
                v-if="showNumericValues && node.bias !== undefined"
                :class="editable ? 'cursor-ew-resize' : ''"
                @mouseenter="hoveredBias = { layerIdx: node.layerIdx - 1, nodeIdx: node.nodeIdx }"
                @mouseleave="hoveredBias = null"
                @pointerdown="
                  startScrubOrClick(
                    $event,
                    {
                      kind: 'bias',
                      layerIdx: node.layerIdx - 1,
                      nodeIdx: node.nodeIdx,
                      anchorX: node.x,
                      anchorY: node.y + node.r + 16,
                    },
                    node.bias
                  )
                "
                @wheel.prevent="onBiasWheel($event, node)"
                @click.stop
              >
                <rect
                  :x="node.x - 28"
                  :y="node.y + node.r + 5"
                  width="56"
                  height="18"
                  rx="5"
                  :fill="isBiasActive(node) ? '#18181b' : '#09090b'"
                  :stroke="
                    isBiasActive(node)
                      ? '#22c55e'
                      : hoveredBias?.layerIdx === node.layerIdx - 1 && hoveredBias?.nodeIdx === node.nodeIdx
                        ? '#e4e4e7'
                        : '#3f3f46'
                  "
                  :stroke-width="isBiasActive(node) ? 1.8 : 1"
                />
                <text
                  :x="node.x"
                  :y="node.y + node.r + 17"
                  text-anchor="middle"
                  class="fill-zinc-200 font-mono text-[9.5px] font-medium"
                >
                  b={{ node.bias >= 0 ? '+' : '' }}{{ node.bias.toFixed(2) }}
                </text>
              </g>
            </g>

            <!-- Ellipsis indicator if input layer is truncated -->
            <text
              v-if="layer.truncated"
              :x="layer.x - 16"
              :y="height - 10"
              text-anchor="end"
              class="fill-zinc-400 text-[10px] font-medium"
            >
              ⋮ ({{ layer.totalCount }} пікселів)
            </text>
          </g>
        </svg>
      </div>

      <!-- Inline Floating Editor Popover (positioned outside overflow-hidden so never clipped) -->
      <div
        v-if="editable && activeEdit"
        class="absolute z-30 w-60 rounded-xl border border-zinc-700 bg-zinc-950/95 p-3 shadow-2xl backdrop-blur-md"
        :style="popoverStyle"
        @click.stop
        @pointerdown.stop
      >
        <div class="mb-2 flex items-center justify-between gap-2">
          <span class="text-xs font-semibold text-zinc-100">{{ activeEditTitle }}</span>
          <button
            type="button"
            class="rounded p-0.5 text-zinc-400 hover:bg-zinc-800 hover:text-zinc-100 cursor-pointer"
            @click="activeEdit = null"
          >
            <X class="h-3.5 w-3.5" />
          </button>
        </div>

        <div class="space-y-2.5">
          <div class="flex items-center gap-2">
            <input
              type="range"
              class="flex-1"
              :min="activeEditRange[0]"
              :max="activeEditRange[1]"
              :step="editStep"
              :value="activeEditValue"
              @input="onPopoverSliderInput"
            />
            <input
              type="number"
              class="w-16 rounded-md border border-zinc-700 bg-zinc-900 px-1.5 py-1 text-right font-mono text-xs text-zinc-100 focus:border-emerald-500 focus:outline-none"
              :min="activeEditRange[0]"
              :max="activeEditRange[1]"
              :step="editStep"
              :value="activeEditValue.toFixed(2)"
              @input="onPopoverNumberInput"
            />
          </div>

          <div class="grid grid-cols-3 gap-1.5 text-xs font-mono">
            <button
              type="button"
              class="rounded-md border border-zinc-700 bg-zinc-900 py-1 text-zinc-200 hover:bg-zinc-800 cursor-pointer"
              @click="nudgePopover(-0.5)"
            >
              −0.5
            </button>
            <button
              type="button"
              class="rounded-md border border-zinc-700 bg-zinc-900 py-1 text-zinc-200 hover:bg-zinc-800 cursor-pointer"
              @click="setPopoverZero"
            >
              0
            </button>
            <button
              type="button"
              class="rounded-md border border-zinc-700 bg-zinc-900 py-1 text-zinc-200 hover:bg-zinc-800 cursor-pointer"
              @click="nudgePopover(0.5)"
            >
              +0.5
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Built-in visual legend + on-graph edit hint -->
    <div class="mt-2.5 flex flex-wrap items-center justify-between gap-3 rounded-lg border border-zinc-800/80 bg-zinc-950/70 px-3.5 py-2 text-xs text-zinc-400">
      <div class="flex flex-wrap items-center gap-4">
        <div class="flex items-center gap-2">
          <span class="font-medium text-zinc-300">Ваги:</span>
          <span class="inline-flex items-center gap-1.5">
            <span class="h-2.5 w-5 rounded-sm bg-red-500" />
            <span>Червона (&lt; 0)</span>
          </span>
          <span class="inline-flex items-center gap-1.5">
            <span class="h-2.5 w-5 rounded-sm border border-zinc-700 bg-black" />
            <span>Чорна (0)</span>
          </span>
          <span class="inline-flex items-center gap-1.5">
            <span class="h-2.5 w-5 rounded-sm bg-[#22d35e]" />
            <span>Зелена (&gt; 0)</span>
          </span>
        </div>
      </div>

      <div class="flex flex-wrap items-center gap-3">
        <div v-if="editable" class="text-[11px] text-emerald-400/90 font-medium">
          Підказка: натисніть, потягніть вбік або прокрутіть колесом будь-яку вагу чи b прямо на графі
        </div>
        <div class="flex items-center gap-2">
          <span class="font-medium text-zinc-300">Активація нейрона:</span>
          <span class="inline-flex items-center gap-1">
            <span class="h-3.5 w-3.5 rounded-full border border-white bg-black" />
            <span>0 (чорний)</span>
          </span>
          <span>→</span>
          <span class="inline-flex items-center gap-1">
            <span class="h-3.5 w-3.5 rounded-full border border-white bg-white" />
            <span>1 (білий), контур завжди білий</span>
          </span>
        </div>
      </div>
    </div>
  </div>
</template>
