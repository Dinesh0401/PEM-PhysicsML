import csv
import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from src.calibrate_curve import features, fit, readings, run, scores


class CalibrationTests(unittest.TestCase):
    def test_known_curve(self):
        i = np.array([0.1, 0.5, 1, 2, 3])
        v = 1.6 + 0.04 * np.log(i) + 0.1 * i
        np.testing.assert_allclose(fit(i, v), [1.6, 0.04, 0.1])

    def test_undefined_fit(self):
        for i in [0, -1, np.nan, np.inf]:
            with self.assertRaises(ValueError):
                features([i])
        with self.assertRaises(ValueError):
            fit([1, 1, 1], [1.6, 1.6, 1.6])

    def test_millivolts_and_sign(self):
        expected = [15, np.sqrt(250), 5]
        np.testing.assert_allclose(scores(np.array([1.72, 1.69]), 1.7), expected)

    def test_split_and_prediction_independence(self):
        with TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
            folder = Path(tmp)
            header = "cell,cycle,step_index,current_A,voltage_V\n"
            train = folder / "train.csv"
            train.write_text(header + "".join(
                f"PEM2,{c},{s},{s/10},{1.6 + s/100 + c/100}\n"
                for c in range(6) for s in range(30, 0, -1)))
            val = folder / "validation.csv"
            predictions = []
            for target in [1.8, 2.1]:
                val.write_text(header + "".join(
                    f"PEM2,6,{s},{s/10},{target}\n" for s in range(1, 31)))
                run(folder)  # Fixture intentionally has no test.csv
                with (folder / "pem2_validation.csv").open() as stream:
                    rows = list(csv.DictReader(stream))
                self.assertEqual(len(rows), 30)
                self.assertAlmostEqual(float(rows[0]["previous_cycle_V"]), 1.66)
                predictions.append([r["predicted_V"] for r in rows])
            self.assertEqual(*predictions)
            with self.assertRaises(ValueError):
                readings(val, range(6))
