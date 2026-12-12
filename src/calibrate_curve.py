"""Phase 4. Fit PEM2 on sessions 0–5 and evaluate on session 6 only."""
import csv
from pathlib import Path

import numpy as np


def readings(path, cycles):
    """Return PEM2 rows sorted by (cycle, step) so sweeps align by step."""
    points = {}
    with path.open(encoding="utf8", newline="") as stream:
        for row in csv.DictReader(stream):
            if row["cell"] != "PEM2":
                continue
            key = int(row["cycle"]), int(row["step_index"])
            if key in points:
                raise ValueError(f"Repeated PEM2 reading {key}")
            points[key] = float(row["current_A"]), float(row["voltage_V"])
    keys = [(c, s) for c in cycles for s in range(1, 31)]
    if set(points) != set(keys):
        raise ValueError(f"Unexpected cycle or missing PEM2 steps in {path}")
    values = np.array([points[k] for k in keys])
    if not np.isfinite(values).all() or (values <= 0).any():
        raise ValueError("Expected finite positive amperes and volts")
    return values.T


def features(current_a):
    """Columns for V = a + b ln(I / 1 A) + r I, with I in amperes."""
    current_a = np.asarray(current_a, dtype=float)
    if not np.isfinite(current_a).all() or (current_a <= 0).any():
        raise ValueError("Logarithm requires positive finite current")
    return np.column_stack([np.ones_like(current_a), np.log(current_a), current_a])


def fit(current_a, voltage_v):
    coefficients, _, rank, _ = np.linalg.lstsq(features(current_a), voltage_v, rcond=None)
    if rank < 3 or not np.isfinite(coefficients).all():
        raise ValueError("Need a valid sweep with at least three distinct currents")
    return coefficients


def scores(actual, predicted):
    error_mv = 1000 * (actual - predicted)
    return np.mean(abs(error_mv)), np.sqrt(np.mean(error_mv**2)), np.mean(error_mv)


def run(folder=Path("data/processed")):
    train_i, train_v = readings(folder / "train.csv", range(6))
    coefficients = fit(train_i, train_v)
    val_i, val_v = readings(folder / "validation.csv", [6])
    prediction = features(val_i) @ coefficients
    previous = train_v[-30:]  # Cycle 5 voltage at the same sweep step
    print("PEM2 | V = %.8f + %.8f ln(I / 1 A) + %.8f I" % tuple(coefficients))
    print("Errors in mV                  MAE     RMSE     Bias")
    for name, actual, estimate in [
        ("Train, cycles 0–5", train_v, features(train_i) @ coefficients),
        ("Validation, cycle 6", val_v, prediction),
        ("Repeat cycle 5 by step", val_v, previous),
    ]:
        mae, rmse, bias = scores(actual, estimate)
        print(f"{name:26} {mae:6.2f}   {rmse:6.2f}   {bias:+6.2f}")
    with (folder / "pem2_validation.csv").open("w", newline="", encoding="utf8") as out:
        writer = csv.writer(out)
        writer.writerow(["step", "current_A", "actual_V", "predicted_V",
                         "actual_minus_predicted_mV", "previous_cycle_V"])
        for step, (i, v, pred, last) in enumerate(zip(val_i, val_v, prediction, previous), 1):
            writer.writerow([step, i, v, pred, 1000 * (v - pred), last])


if __name__ == "__main__":
    run()
