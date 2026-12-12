import io
import unittest

from src.prepare_data import aggregate, common_sweep, split


class DataTests(unittest.TestCase):
    def test_idle_and_repeat(self):
        stream = io.StringIO("current_A,voltage_V,step_index\n0,0,0\n1,1.6,2\n3,1.8,2\n")
        points, counts = aggregate(stream)
        self.assertEqual(counts["idle"], 1)
        self.assertEqual(counts["repeated_active_rows"], 1)
        self.assertEqual(len(points), 1)
        self.assertAlmostEqual(points[0][1], 2)
        self.assertAlmostEqual(points[0][2], 1.7)

    def test_invalid_rows(self):
        for row in ["1,,1", "1,nan,2", "0,0,0", "-1,1.6,1"]:
            with self.subTest(row=row), self.assertRaises(ValueError):
                aggregate(io.StringIO("current_A,voltage_V,step_index\n" + row))

    def test_sweep(self):
        points = [(i, 31 - i, 1.8, 1) for i in range(1, 31)]
        self.assertEqual(common_sweep(points + [(31, 2, 1.8, 1)]), points)
        with self.assertRaises(ValueError):
            common_sweep(points[1:])
        with self.assertRaises(ValueError):
            common_sweep(points[:-1] + [(30, 3, 1.8, 1)])

    def test_whole_cycles(self):
        self.assertEqual([split(c) for c in range(9)],
                         ["train"] * 6 + ["validation", "test", "test"])
