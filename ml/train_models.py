import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.io import loadmat


ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "ml" / "data"
OUT_DIR = ROOT / "src" / "data"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def sigmoid(z: np.ndarray) -> np.ndarray:
    z_clip = np.clip(z, -40.0, 40.0)
    return 1.0 / (1.0 + np.exp(-z_clip))


def print_ascii_digit(img_flat: np.ndarray, label: int) -> None:
    img = img_flat.reshape(28, 28)
    print(f"\n--- ASCII Preview (label={label}) ---")
    for row in img[::2]:  # compact 14 rows
        line = "".join("#" if px > 0.5 else ("+" if px > 0.2 else " ") for px in row)
        print(line)


def shift_images(images: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Randomly shift 28x28 images by -1, 0, or +1 pixel in X and Y."""
    n = images.shape[0]
    imgs = images.reshape(n, 28, 28)
    padded = np.pad(imgs, ((0, 0), (1, 1), (1, 1)), mode="constant")
    dx = rng.integers(-1, 2, size=n)
    dy = rng.integers(-1, 2, size=n)
    out = np.empty_like(imgs)
    for i in range(n):
        y0 = 1 - dy[i]
        x0 = 1 - dx[i]
        out[i] = padded[i, y0 : y0 + 28, x0 : x0 + 28]
    return out.reshape(n, 784)


def load_mnist():
    mat_path = DATA_DIR / "mnist-original.mat"
    if not mat_path.exists():
        raise FileNotFoundError(f"Expected {mat_path}")
    mat = loadmat(str(mat_path))
    # mnist-original.mat typically has 'data' (784, 70000) and 'label' (1, 70000)
    x_raw = mat["data"].T.astype(np.float32) / 255.0  # (70000, 784)
    y_raw = mat["label"].ravel().astype(np.int64)     # (70000,)

    # Inspect dataset with pandas
    df_meta = pd.DataFrame({
        "label": y_raw,
        "mean_intensity": x_raw.mean(axis=1),
        "split": np.where(np.arange(len(y_raw)) < 60000, "train", "test"),
    })
    print("Dataset shape:", x_raw.shape)
    print("Class counts (via pandas):")
    print(df_meta.groupby(["split", "label"]).size().unstack(fill_value=0))

    # Print ASCII preview of digit '2' and '3' to verify upright orientation
    for target_digit in (2, 3):
        idx = int(np.where(y_raw == target_digit)[0][0])
        print_ascii_digit(x_raw[idx], target_digit)

    x_train, y_train = x_raw[:60000], y_raw[:60000]
    x_test, y_test = x_raw[60000:], y_raw[60000:]
    return x_train, y_train, x_test, y_test


def train_mnist_mlp():
    rng = np.random.default_rng(42)
    x_train, y_train, x_test, y_test = load_mnist()

    arch = [784, 32, 16, 10]
    weights = []
    biases = []
    # Xavier/Glorot uniform initialization for Sigmoid layers
    for i in range(len(arch) - 1):
        in_d, out_d = arch[i], arch[i + 1]
        limit = np.sqrt(6.0 / (in_d + out_d))
        weights.append(rng.uniform(-limit, limit, size=(in_d, out_d)).astype(np.float32))
        biases.append(np.zeros((1, out_d), dtype=np.float32))

    # Adam state
    m_w = [np.zeros_like(w) for w in weights]
    v_w = [np.zeros_like(w) for w in weights]
    m_b = [np.zeros_like(b) for b in biases]
    v_b = [np.zeros_like(b) for b in biases]

    lr = 0.003
    beta1, beta2, eps = 0.9, 0.999, 1e-8
    batch_size = 128
    epochs = 28
    step = 0

    y_train_onehot = np.eye(10, dtype=np.float32)[y_train]

    for epoch in range(1, epochs + 1):
        perm = rng.permutation(len(x_train))
        x_aug = shift_images(x_train[perm], rng)
        y_shuf = y_train_onehot[perm]

        epoch_loss = 0.0
        n_batches = 0
        for start in range(0, len(x_train), batch_size):
            xb = x_aug[start : start + batch_size]
            yb = y_shuf[start : start + batch_size]
            bs = xb.shape[0]

            # Forward
            acts = [xb]
            a = xb
            for w, b in zip(weights, biases):
                z = a @ w + b
                a = sigmoid(z)
                acts.append(a)

            # Binary cross-entropy loss on sigmoid outputs
            a_out = np.clip(acts[-1], 1e-7, 1.0 - 1e-7)
            loss = -np.mean(yb * np.log(a_out) + (1.0 - yb) * np.log(1.0 - a_out))
            epoch_loss += float(loss)
            n_batches += 1

            # Backward: dL/dz_out for BCE + sigmoid is cleanly (a_out - y) / bs
            delta = (acts[-1] - yb) / bs
            grad_w = [None] * len(weights)
            grad_b = [None] * len(biases)

            for l in range(len(weights) - 1, -1, -1):
                grad_w[l] = acts[l].T @ delta
                grad_b[l] = np.sum(delta, axis=0, keepdims=True)
                if l > 0:
                    da = delta @ weights[l].T
                    delta = da * (acts[l] * (1.0 - acts[l]))

            # Adam update
            step += 1
            for l in range(len(weights)):
                m_w[l] = beta1 * m_w[l] + (1.0 - beta1) * grad_w[l]
                v_w[l] = beta2 * v_w[l] + (1.0 - beta2) * (grad_w[l] ** 2)
                m_hat = m_w[l] / (1.0 - beta1**step)
                v_hat = v_w[l] / (1.0 - beta2**step)
                weights[l] -= lr * m_hat / (np.sqrt(v_hat) + eps)

                m_b[l] = beta1 * m_b[l] + (1.0 - beta1) * grad_b[l]
                v_b[l] = beta2 * v_b[l] + (1.0 - beta2) * (grad_b[l] ** 2)
                mb_hat = m_b[l] / (1.0 - beta1**step)
                vb_hat = v_b[l] / (1.0 - beta2**step)
                biases[l] -= lr * mb_hat / (np.sqrt(vb_hat) + eps)

        # Evaluate on test set every few epochs & last epoch
        if epoch % 5 == 0 or epoch == epochs:
            a = x_test
            for w, b in zip(weights, biases):
                a = sigmoid(a @ w + b)
            preds = np.argmax(a, axis=1)
            acc = float(np.mean(preds == y_test))
            print(f"Epoch {epoch:2d}/{epochs} | BCE Loss: {epoch_loss/n_batches:.4f} | Test Acc: {acc*100:.2f}%")

    # Final evaluation
    a = x_test
    for w, b in zip(weights, biases):
        a = sigmoid(a @ w + b)
    preds = np.argmax(a, axis=1)
    test_acc = float(np.mean(preds == y_test))
    print(f"\nFinal MNIST Test Accuracy: {test_acc*100:.2f}%")

    # Export mnist-weights.json with convention weights[toIdx][fromIdx]
    export_layers = []
    for w, b in zip(weights, biases):
        export_layers.append({
            "weights": np.round(w.T, 4).tolist(),
            "biases": np.round(b.ravel(), 4).tolist(),
        })

    mnist_payload = {
        "architecture": arch,
        "activation": "sigmoid",
        "testAccuracy": round(test_acc, 4),
        "layers": export_layers,
    }
    (OUT_DIR / "mnist-weights.json").write_text(json.dumps(mnist_payload))
    print(f"Saved {OUT_DIR / 'mnist-weights.json'} ({(OUT_DIR / 'mnist-weights.json').stat().st_size / 1024:.1f} KB)")

    # Export 10 high-confidence test samples (one per digit 0..9)
    samples = []
    for digit in range(10):
        candidates = np.where((y_test == digit) & (preds == digit))[0]
        scores = a[candidates, digit]
        best_idx = candidates[int(np.argmax(scores))]
        samples.append({
            "digit": digit,
            "pixels": np.round(x_test[best_idx], 3).tolist(),
        })
    (OUT_DIR / "mnist-samples.json").write_text(json.dumps(samples))
    print(f"Saved {OUT_DIR / 'mnist-samples.json'}")


def train_multiplication_mlp():
    rng = np.random.default_rng(7)
    # Dense grid on [-2, 2] x [-2, 2]
    grid = np.linspace(-2.0, 2.0, 25, dtype=np.float64)
    g1, g2 = np.meshgrid(grid, grid)
    x_train = np.stack([g1.ravel(), g2.ravel()], axis=1)
    y_train = (x_train[:, 0] * x_train[:, 1]).reshape(-1, 1)

    # 2 -> 4 (sigmoid) -> 1 (linear)
    # Initialize near symmetric polarization pattern so Adam converges reliably to crisp weights
    w1 = np.array([
        [ 0.6, -0.6,  0.6, -0.6],
        [ 0.6, -0.6, -0.6,  0.6],
    ], dtype=np.float64) + rng.normal(0, 0.05, size=(2, 4))
    b1 = np.array([[1.2, 1.2, 1.2, 1.2]], dtype=np.float64) + rng.normal(0, 0.05, size=(1, 4))
    w2 = np.array([[2.0], [2.0], [-2.0], [-2.0]], dtype=np.float64) + rng.normal(0, 0.1, size=(4, 1))
    b2 = np.zeros((1, 1), dtype=np.float64)

    params = [w1, b1, w2, b2]
    m_p = [np.zeros_like(p) for p in params]
    v_p = [np.zeros_like(p) for p in params]
    lr = 0.015
    beta1, beta2, eps = 0.9, 0.999, 1e-8

    n = x_train.shape[0]
    for step in range(1, 5001):
        z1 = x_train @ params[0] + params[1]
        a1 = sigmoid(z1)
        y_hat = a1 @ params[2] + params[3]

        diff = y_hat - y_train
        mse = float(np.mean(diff**2))

        dy = (2.0 / n) * diff
        dw2 = a1.T @ dy
        db2 = np.sum(dy, axis=0, keepdims=True)
        da1 = dy @ params[2].T
        dz1 = da1 * (a1 * (1.0 - a1))
        dw1 = x_train.T @ dz1
        db1 = np.sum(dz1, axis=0, keepdims=True)

        grads = [dw1, db1, dw2, db2]
        for i, (p, g) in enumerate(zip(params, grads)):
            m_p[i] = beta1 * m_p[i] + (1.0 - beta1) * g
            v_p[i] = beta2 * v_p[i] + (1.0 - beta2) * (g**2)
            mh = m_p[i] / (1.0 - beta1**step)
            vh = v_p[i] / (1.0 - beta2**step)
            p -= lr * mh / (np.sqrt(vh) + eps)

        if step % 1000 == 0 or step == 5000:
            print(f"Mul Step {step:4d} | MSE: {mse:.6f}")

    # Test on random uniform points in [-2, 2]^2
    x_test = rng.uniform(-2.0, 2.0, size=(500, 2))
    y_test = (x_test[:, 0] * x_test[:, 1]).reshape(-1, 1)
    y_pred = sigmoid(x_test @ params[0] + params[1]) @ params[2] + params[3]
    test_mse = float(np.mean((y_pred - y_test) ** 2))
    print(f"Final Multiplication Test MSE on [-2, 2]^2: {test_mse:.6f}")

    mul_payload = {
        "architecture": [2, 4, 1],
        "activations": ["sigmoid", "linear"],
        "testMse": round(test_mse, 6),
        "layers": [
            {
                "weights": np.round(params[0].T, 4).tolist(),
                "biases": np.round(params[1].ravel(), 4).tolist(),
                "activation": "sigmoid",
            },
            {
                "weights": np.round(params[2].T, 4).tolist(),
                "biases": np.round(params[3].ravel(), 4).tolist(),
                "activation": "linear",
            },
        ],
    }
    (OUT_DIR / "mul-weights.json").write_text(json.dumps(mul_payload, indent=2))
    print(f"Saved {OUT_DIR / 'mul-weights.json'}")


if __name__ == "__main__":
    train_mnist_mlp()
    train_multiplication_mlp()
