"""Check the demo snapshot and the two Streamlit input modes without a server."""
from pathlib import Path
import unittest

import numpy as np
from streamlit.testing.v1 import AppTest

from app import load_demo
from src.neural_models import predict


class DemoTests(unittest.TestCase):
    def test_bundled_predictions_match_all_60_measurements(self):
        models, rows = load_demo()
        self.assertEqual({(int(r["cycle"]), int(r["step"])) for r in rows},
                         {(c, s) for c in (7, 8) for s in range(1, 31)})
        self.assertEqual(len(rows), 60)
        outputs = predict(models, [float(r["current_A"]) for r in rows])
        for key, predictions in outputs.items():
            reference = [float(r[key + "_V"]) for r in rows]
            np.testing.assert_allclose(predictions, reference, atol=1e-8, rtol=0)

    def demo(self):
        app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=15)
        app.run()
        self.assertFalse(app.exception)
        return app

    def test_cycles_step_and_zoom(self):
        app = self.demo()
        self.assertEqual(app.metric[2].value, "1.72454 V")
        self.assertEqual(app.metric[2].delta, "+29.97 mV")
        app.selectbox[0].select(8).run()
        self.assertEqual(app.metric[2].value, "1.72397 V")
        app.slider[0].set_value(1).run()
        app.toggle[0].set_value(True).run()
        self.assertFalse(app.exception)
        self.assertIn("Zero is the physics curve", app.caption[1].value)

    def test_custom_current_and_optional_voltage(self):
        app = self.demo()
        app.radio[0].set_value("Custom current").run()
        self.assertFalse(app.exception)
        self.assertEqual(app.metric[0].value, "1.72620 V")
        self.assertFalse(app.metric[0].delta)
        app.number_input[1].set_value(1.7).run()
        self.assertEqual(app.metric[0].delta, "-26.20 mV")
        for current in [0.1, 3.0]:
            app.number_input[0].set_value(current).run()
            self.assertFalse(app.exception)
            self.assertEqual(len(app.metric), 3)
