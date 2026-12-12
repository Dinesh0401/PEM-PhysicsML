import csv
import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np

from src.evaluate_models import compare
from src.neural_models import loss_grad, predict, train_models


def sweep(folder, file, cycles, offset=0):
    path = folder / (file + ".csv")
    with path.open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["cell", "cycle", "step_index", "current_A", "voltage_V"])
        for c in cycles:
            for s in range(1, 31):
                i = (31 - s) / 10
                writer.writerow(["PEM2", c, s, i, 1.6 + 0.04*np.log(i) + 0.1*i + offset])


class NetworkTests(unittest.TestCase):
    def test_gradients_against_finite_differences(self):
        rng = np.random.default_rng(2)
        p = rng.normal(size=25)
        x = rng.normal(size=(7, 1))
        grid = rng.normal(size=(11, 1))
        for weight in (0., 0.1):
            args = x, x[:, 0]**2, grid, grid[:, 0], weight
            _, grad = loss_grad(p, *args)
            eps = 1e-6
            numeric = [(loss_grad(p + d, *args)[0] - loss_grad(p - d, *args)[0])
                       / (2*eps) for d in np.eye(25) * eps]
            np.testing.assert_allclose(grad, numeric, atol=1e-7)

    def test_physics_weight_matters(self):
        p = np.ones(25) / 8
        x = np.array([[0.], [1.]])
        args = p, x, x.ravel(), x, x.ravel()
        plain, grad = loss_grad(*args, 0.)
        informed, informed_grad = loss_grad(*args, 0.1)
        self.assertGreater(informed, plain)
        self.assertFalse(np.allclose(grad, informed_grad))

    @patch("src.neural_models.EPOCHS", 50)
    def test_training_only_needs_train_file(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            sweep(folder, "train", range(6))
            a = train_models(folder)
            b = train_models(folder)
            for key in a:
                np.testing.assert_array_equal(a[key], b[key])
            self.assertFalse(np.allclose(a["NN"], a["PINN"]))
            self.assertAlmostEqual(predict(a, [1.])["curve"][0], 1.7)

    @patch("src.neural_models.EPOCHS", 50)
    def test_test_labels_cannot_change_any_prediction(self):
        with TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
            folder = Path(tmp)
            sweep(folder, "train", range(6))
            np.savez(folder / "pem2_models.npz", **train_models(folder))
            sweep(folder, "validation", [6], 0.01)
            outputs = []
            for offset in (0., 0.3):
                sweep(folder, "test", [7, 8], offset)
                compare(folder)
                with (folder / "pem2_test_predictions.csv").open() as f:
                    rows = list(csv.reader(f))[1:]
                self.assertEqual(len(rows), 60)
                self.assertEqual(rows[0][-1], rows[30][-1])
                self.assertAlmostEqual(float(rows[20][-1]), 1.71)
                outputs.append([r[4:] for r in rows])
            self.assertEqual(*outputs)
