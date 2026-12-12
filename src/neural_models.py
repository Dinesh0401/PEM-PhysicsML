"""Phase 5. Two small NumPy networks, differing only in the slope penalty."""
from pathlib import Path

import numpy as np

from src.calibrate_curve import features, fit, readings, scores

SEEDS = (0, 1, 2)
EPOCHS = 2500
WEIGHT = 0.1
FOLDER = Path("data/processed")


def forward(params, x):
    """One input, eight tanh units, one linear output. x has shape (n, 1)."""
    w, b, v = params[:-1].reshape(3, -1)
    hidden = np.tanh(x * w + b)
    return hidden @ v + params[-1]


def loss_grad(params, x, y, grid, slope, weight):
    """Differentiate MSE + weight * MSE(dy/dx, target slope) by hand."""
    w, b, v = params[:-1].reshape(3, -1)
    h = np.tanh(x * w + b)
    error = h @ v + params[-1] - y
    loss = np.mean(error**2)
    delta = 2 * error / len(y)
    dh = delta[:, None] * v * (1 - h**2)
    dw = (dh * x).sum(axis=0)
    db = dh.sum(axis=0)
    dv = delta @ h

    if weight:
        # For h = tanh(wx + b), dy/dx = sum(v * w * (1 - h²)).
        g = np.tanh(grid * w + b)
        q = 1 - g**2
        residual = q @ (w * v) - slope
        loss += weight * np.mean(residual**2)
        factor = (2 * weight / len(grid)) * residual[:, None] * q
        dz = -2 * factor * g * w * v
        dw += (factor * v + dz * grid).sum(axis=0)
        db += dz.sum(axis=0)
        dv += (factor * w).sum(axis=0)
    return loss, np.r_[dw, db, dv, delta.sum()]


def train(x, y, grid, slope, weight, seed):
    """Full-batch Adam with fixed epochs. No validation or test labels."""
    rng = np.random.default_rng(seed)
    params = np.r_[rng.normal(0, 0.7, 8), np.zeros(8), rng.normal(0, 0.3, 8), 0.]
    m = s = 0.
    for t in range(1, EPOCHS + 1):
        _, grad = loss_grad(params, x, y, grid, slope, weight)
        m = 0.9 * m + 0.1 * grad
        s = 0.999 * s + 0.001 * grad**2
        params -= 0.01 * (m / (1 - 0.9**t)) / (np.sqrt(s / (1 - 0.999**t)) + 1e-8)
    return params


def train_models(folder=FOLDER):
    current, voltage = readings(folder / "train.csv", range(6))
    curve = fit(current, voltage)
    mu_i, sd_i = current.mean(), current.std()
    mu_v, sd_v = voltage.mean(), voltage.std()
    x = ((current - mu_i) / sd_i)[:, None]
    y = (voltage - mu_v) / sd_v

    # Phase 4: V = a + b ln(I / 1 A) + r I. Convert dV/dI to dy/dx.
    amps = np.linspace(current.min(), current.max(), 64)
    grid = ((amps - mu_i) / sd_i)[:, None]
    slope = (curve[1] / amps + curve[2]) * sd_i / sd_v
    models = {"curve": curve, "scale": [mu_i, sd_i, mu_v, sd_v]}
    for name, weight in [("NN", 0.), ("PINN", WEIGHT)]:
        models[name] = np.array([train(x, y, grid, slope, weight, seed) for seed in SEEDS])
    return models


def predict(models, current):
    """Average the three paired runs for each network in volts."""
    basis = features(current)
    mu_i, sd_i, mu_v, sd_v = models["scale"]
    x = ((basis[:, 2] - mu_i) / sd_i)[:, None]
    result = {"curve": basis @ models["curve"]}
    for name in ("NN", "PINN"):
        predictions = [forward(p, x) for p in models[name]]
        result[name] = mu_v + sd_v * np.mean(predictions, axis=0)
    return result


if __name__ == "__main__":
    models = train_models()
    np.savez(FOLDER / "pem2_models.npz", **models)
    current, actual = readings(FOLDER / "validation.csv", [6])
    print("Cycle 6 validation | MAE, RMSE, signed bias in mV")
    for name, prediction in predict(models, current).items():
        print(name, " ".join(f"{value:.3f}" for value in scores(actual, prediction)))
