export function clamp(val: number, min: number, max: number): number {
  return Math.max(min, Math.min(max, val))
}

/**
 * Maps a neuron weight to a color:
 * w > 0: black -> green (#22d35e / rgb(34, 211, 94))
 * w = 0: black (#000000)
 * w < 0: black -> red (#ef4444 / rgb(239, 68, 68))
 */
export function weightToColor(w: number, maxAbs = 1.5): string {
  const safeMax = maxAbs > 0 ? maxAbs : 1
  const t = clamp(Math.abs(w) / safeMax, 0, 1)
  if (w > 1e-6) {
    const r = Math.round(34 * t)
    const g = Math.round(211 * t)
    const b = Math.round(94 * t)
    return `rgb(${r}, ${g}, ${b})`
  }
  if (w < -1e-6) {
    const r = Math.round(239 * t)
    const g = Math.round(68 * t)
    const b = Math.round(68 * t)
    return `rgb(${r}, ${g}, ${b})`
  }
  return 'rgb(0, 0, 0)'
}

/**
 * Maps a neuron activation value to a grayscale fill from black (min) to white (max).
 * Note: neuron outline is always white (#ffffff).
 */
export function activationToFill(val: number, min = 0, max = 1): string {
  const span = max - min
  const t = span > 1e-9 ? clamp((val - min) / span, 0, 1) : 0.5
  const c = Math.round(t * 255)
  return `rgb(${c}, ${c}, ${c})`
}

/**
 * Returns contrasting text color (white on dark fill, black on bright fill)
 * for numeric labels rendered inside a neuron circle.
 */
export function activationToTextColor(val: number, min = 0, max = 1): string {
  const span = max - min
  const t = span > 1e-9 ? clamp((val - min) / span, 0, 1) : 0.5
  return t > 0.55 ? '#09090b' : '#fafafa'
}
