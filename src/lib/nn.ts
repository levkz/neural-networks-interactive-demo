export type ActivationType = 'linear' | 'sigmoid'

export interface LayerParams {
  weights: number[][] // [toIdx][fromIdx]
  biases: number[] // [toIdx]
  activation: ActivationType
}

export interface NetworkModel {
  architecture: number[]
  layers: LayerParams[]
}

export interface ForwardResult {
  preActivations: number[][] // z for each layer (index 0 = layer 1)
  activations: number[][] // [input, layer1, ..., output]
}

export function sigmoid(z: number): number {
  const zc = Math.max(-40, Math.min(40, z))
  return 1 / (1 + Math.exp(-zc))
}

export function sigmoidDerivativeFromZ(z: number): number {
  const s = sigmoid(z)
  return s * (1 - s)
}

export function sigmoidDerivativeFromA(a: number): number {
  return a * (1 - a)
}

export function softplus(z: number): number {
  if (z > 30) return z
  if (z < -30) return Math.exp(z)
  return Math.log(1 + Math.exp(z))
}

export function forwardPass(input: number[], layers: LayerParams[]): ForwardResult {
  const activations: number[][] = [input.slice()]
  const preActivations: number[][] = []

  let current = input
  for (const layer of layers) {
    const outDim = layer.weights.length
    const zVec = new Array<number>(outDim)
    const aVec = new Array<number>(outDim)

    for (let j = 0; j < outDim; j++) {
      const wRow = layer.weights[j]
      let sum = layer.biases[j] ?? 0
      for (let i = 0; i < current.length; i++) {
        sum += wRow[i] * current[i]
      }
      zVec[j] = sum
      aVec[j] = layer.activation === 'sigmoid' ? sigmoid(sum) : sum
    }

    preActivations.push(zVec)
    activations.push(aVec)
    current = aVec
  }

  return { preActivations, activations }
}

export interface LayerGradients {
  dWeights: number[][]
  dBiases: number[]
}

export interface TrainStepResult {
  loss: number
  gradients: LayerGradients[]
}

/**
 * Performs one full-batch MSE backpropagation + gradient descent step in-place on layers.
 */
export function trainStep(
  dataset: Array<{ x: number[]; y: number[] }>,
  layers: LayerParams[],
  lr: number
): TrainStepResult {
  const nSamples = dataset.length
  const numLayers = layers.length

  const accW: number[][][] = layers.map((l) =>
    l.weights.map((row) => new Array<number>(row.length).fill(0))
  )
  const accB: number[][] = layers.map((l) => new Array<number>(l.biases.length).fill(0))

  let totalLoss = 0

  for (const sample of dataset) {
    const { activations } = forwardPass(sample.x, layers)
    const yHat = activations[numLayers]

    // MSE loss derivative w.r.t. output activation: (2 / outDim) * (yHat - y)
    const outDim = yHat.length
    let delta = new Array<number>(outDim)
    for (let k = 0; k < outDim; k++) {
      const diff = yHat[k] - sample.y[k]
      totalLoss += diff * diff
      const dAct =
        layers[numLayers - 1].activation === 'sigmoid'
          ? sigmoidDerivativeFromA(yHat[k])
          : 1
      delta[k] = ((2 * diff) / outDim) * dAct
    }

    for (let l = numLayers - 1; l >= 0; l--) {
      const prevA = activations[l]
      const layer = layers[l]
      const outD = layer.weights.length
      const inD = prevA.length

      for (let j = 0; j < outD; j++) {
        accB[l][j] += delta[j]
        for (let i = 0; i < inD; i++) {
          accW[l][j][i] += delta[j] * prevA[i]
        }
      }

      if (l > 0) {
        const nextDelta = new Array<number>(inD).fill(0)
        for (let i = 0; i < inD; i++) {
          let sum = 0
          for (let j = 0; j < outD; j++) {
            sum += layer.weights[j][i] * delta[j]
          }
          const actDeriv =
            layers[l - 1].activation === 'sigmoid'
              ? sigmoidDerivativeFromA(prevA[i])
              : 1
          nextDelta[i] = sum * actDeriv
        }
        delta = nextDelta
      }
    }
  }

  const outTotal = nSamples * (layers[numLayers - 1]?.biases.length || 1)
  const clip = (g: number) => Math.max(-10, Math.min(10, Number.isFinite(g) ? g : 0))
  const gradients: LayerGradients[] = layers.map((layer, l) => {
    const dWeights = accW[l].map((row, j) =>
      row.map((val, i) => {
        const g = clip(val / nSamples)
        layer.weights[j][i] -= lr * g
        return g
      })
    )
    const dBiases = accB[l].map((val, j) => {
      const g = clip(val / nSamples)
      layer.biases[j] -= lr * g
      return g
    })
    return { dWeights, dBiases }
  })

  return {
    loss: totalLoss / outTotal,
    gradients,
  }
}
