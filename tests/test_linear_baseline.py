import unittest
from src.linear_baseline import predict_voltage, residual


class VoltageTests(unittest.TestCase):
    def test_hand_calculation(self):
        self.assertAlmostEqual(predict_voltage(1.0), 1.70)

    def test_slope(self):
        self.assertAlmostEqual(predict_voltage(1.5) - predict_voltage(0.5), 0.20)

    def test_signed_millivolts(self):
        for measured, expected in [(1.74, 40), (1.70, 0), (1.69, -10)]:
            self.assertAlmostEqual(1000 * residual(measured, 1.70), expected)

    def test_invalid_density(self):
        for j in [0, -1, float('nan'), float('inf')]:
            with self.assertRaises(ValueError):
                predict_voltage(j)

    def test_missing_voltage(self):
        with self.assertRaises(ValueError):
            residual(float('nan'), 1.7)
