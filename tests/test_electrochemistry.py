import unittest

from src.electrochemistry import cell_voltage


class PhysicsTests(unittest.TestCase):
    def test_equilibrium_limit(self):
        v = cell_voltage(0)
        self.assertAlmostEqual(v.total, 1.228840, places=6)
        self.assertEqual((v.anode, v.cathode, v.ohmic), (0, 0, 0))

    def test_worked_example(self):
        v = cell_voltage(1)
        self.assertAlmostEqual(v.anode, 0.354956, places=6)
        self.assertAlmostEqual(v.cathode, 0.118825, places=6)
        self.assertAlmostEqual(v.activation, 0.473781, places=6)
        self.assertAlmostEqual(v.ohmic, 0.15)
        self.assertAlmostEqual(v.total, 1.852621, places=6)

    def test_temperature_shift_at_standard_pressure(self):
        self.assertAlmostEqual(cell_voltage(0, temperature_c=65).total
                               - cell_voltage(0).total, -0.036)

    def test_nernst_stoichiometry(self):
        reference = cell_voltage(0).total
        for gases in ({"h2_bar": 2}, {"o2_bar": 4}):
            with self.subTest(gases=gases):
                self.assertAlmostEqual(cell_voltage(0, **gases).total - reference,
                                       0.00890437, places=8)

    def test_current_response(self):
        low, high = cell_voltage(0.5), cell_voltage(1)
        self.assertEqual(low.reversible, high.reversible)
        self.assertAlmostEqual(high.ohmic, 2 * low.ohmic)
        self.assertGreater(high.activation, low.activation)
        self.assertLess(high.activation, 2 * low.activation)
        self.assertGreater(high.total, low.total)

    def test_only_resistive_loss_changes_with_asr(self):
        a, b = cell_voltage(1.5), cell_voltage(1.5, asr=0.25)
        self.assertEqual(a.activation, b.activation)
        self.assertAlmostEqual(b.total - a.total, 0.15)

    def test_reject_invalid_inputs(self):
        for key, value in (("j", -1), ("j", float("nan")), ("temperature_c", 91),
                           ("temperature_c", -1), ("h2_bar", 0), ("o2_bar", -2),
                           ("alpha_anode", 0), ("alpha_cathode", 1.1),
                           ("j0_anode", 0), ("j0_cathode", float("inf")),
                           ("asr", float("nan"))):
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                cell_voltage(**{"j": 1, key: value})
