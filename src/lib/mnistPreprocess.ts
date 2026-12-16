/**
 * Converts a whiteboard HTMLCanvasElement (white background #ffffff, black ink #000000)
 * into a centered, mass-aligned 28x28 Float32Array(784) normalized to [0, 1] matching MNIST.
 */
export function preprocessCanvasToMnist(canvas: HTMLCanvasElement): Float32Array {
  const w = canvas.width
  const h = canvas.height
  const ctx = canvas.getContext('2d', { willReadFrequently: true })
  const empty = new Float32Array(784)
  if (!ctx || w === 0 || h === 0) return empty

  const imgData = ctx.getImageData(0, 0, w, h).data
  const gray = new Float32Array(w * h)

  let minX = w
  let minY = h
  let maxX = -1
  let maxY = -1

  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      const idx = (y * w + x) * 4
      // Average RGB; background is white (255), ink is black (0)
      const lum = (imgData[idx] + imgData[idx + 1] + imgData[idx + 2]) / 3
      const ink = Math.max(0, Math.min(1, (255 - lum) / 255))
      gray[y * w + x] = ink
      if (ink > 0.08) {
        if (x < minX) minX = x
        if (x > maxX) maxX = x
        if (y < minY) minY = y
        if (y > maxY) maxY = y
      }
    }
  }

  if (maxX < minX || maxY < minY) {
    return empty
  }

  const boxW = maxX - minX + 1
  const boxH = maxY - minY + 1
  const maxDim = Math.max(boxW, boxH)
  const targetBox = 20
  const scale = targetBox / maxDim
  const scaledW = Math.max(1, Math.round(boxW * scale))
  const scaledH = Math.max(1, Math.round(boxH * scale))

  // Draw cropped & scaled stroke onto temporary 20x20 workspace via bilinear-like canvas scaling
  const cropCanvas = document.createElement('canvas')
  cropCanvas.width = boxW
  cropCanvas.height = boxH
  const cropCtx = cropCanvas.getContext('2d')!
  const cropImg = cropCtx.createImageData(boxW, boxH)
  for (let y = 0; y < boxH; y++) {
    for (let x = 0; x < boxW; x++) {
      const v = Math.round(gray[(minY + y) * w + (minX + x)] * 255)
      const p = (y * boxW + x) * 4
      cropImg.data[p] = v
      cropImg.data[p + 1] = v
      cropImg.data[p + 2] = v
      cropImg.data[p + 3] = 255
    }
  }
  cropCtx.putImageData(cropImg, 0, 0)

  const scaledCanvas = document.createElement('canvas')
  scaledCanvas.width = scaledW
  scaledCanvas.height = scaledH
  const scaledCtx = scaledCanvas.getContext('2d')!
  scaledCtx.imageSmoothingEnabled = true
  scaledCtx.imageSmoothingQuality = 'high'
  scaledCtx.drawImage(cropCanvas, 0, 0, boxW, boxH, 0, 0, scaledW, scaledH)
  const scaledData = scaledCtx.getImageData(0, 0, scaledW, scaledH).data

  // Compute center of mass of the scaled glyph
  let massSum = 0
  let comX = 0
  let comY = 0
  const scaledInk = new Float32Array(scaledW * scaledH)
  for (let y = 0; y < scaledH; y++) {
    for (let x = 0; x < scaledW; x++) {
      const val = scaledData[(y * scaledW + x) * 4] / 255
      scaledInk[y * scaledW + x] = val
      massSum += val
      comX += x * val
      comY += y * val
    }
  }

  if (massSum < 1e-5) return empty
  comX /= massSum
  comY /= massSum

  // Place into 28x28 aligning center of mass to (13.5, 13.5)
  const offsetX = Math.round(13.5 - comX)
  const offsetY = Math.round(13.5 - comY)
  const out = new Float32Array(784)
  let peak = 0

  for (let y = 0; y < scaledH; y++) {
    for (let x = 0; x < scaledW; x++) {
      const tx = x + offsetX
      const ty = y + offsetY
      if (tx >= 0 && tx < 28 && ty >= 0 && ty < 28) {
        const val = scaledInk[y * scaledW + x]
        out[ty * 28 + tx] = val
        if (val > peak) peak = val
      }
    }
  }

  if (peak > 0.05) {
    for (let i = 0; i < 784; i++) {
      out[i] = Math.min(1, out[i] / peak)
    }
  }

  return out
}
