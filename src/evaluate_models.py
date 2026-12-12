"""Phase 6. Score saved models without refitting or updating between test cycles."""
import csv

import numpy as np

from src.calibrate_curve import readings, scores
from src.neural_models import FOLDER, predict


def compare(folder=FOLDER):
    # Use the last pre-test sweep as a fixed reference for BOTH test cycles.
    _, last_sweep = readings(folder / "validation.csv", [6])
    current, actual = readings(folder / "test.csv", [7, 8])
    with np.load(folder / "pem2_models.npz", allow_pickle=False) as models:
        predictions = predict(models, current)
    predictions["repeat_C6"] = np.tile(last_sweep, 2)
    if not np.isfinite(list(predictions.values())).all():
        raise ValueError("Invalid model prediction")

    with (folder / "pem2_test_predictions.csv").open("w", newline="", encoding="utf8") as f:
        writer = csv.writer(f)
        writer.writerow(["cycle", "step", "current_A", "actual_V"] +
                        [name + "_V" for name in predictions])
        for i, values in enumerate(zip(current, actual, *predictions.values())):
            writer.writerow([7 + i // 30, 1 + i % 30, *values])

    with (folder / "pem2_scores.csv").open("w", newline="", encoding="utf8") as f:
        writer = csv.writer(f)
        writer.writerow(["cycle", "model", "n", "mae_mV", "rmse_mV", "bias_mV"])
        print("Cycle   Model         MAE     RMSE     Bias (mV)")
        for cycle, rows in [("7", slice(0, 30)), ("8", slice(30, 60)), ("7+8", slice(None))]:
            for name, predicted in predictions.items():
                metrics = scores(actual[rows], predicted[rows])
                writer.writerow([cycle, name, len(actual[rows]), *metrics])
                print(f"{cycle:7} {name:10}", " ".join(f"{v:8.3f}" for v in metrics))


if __name__ == "__main__":
    compare()
