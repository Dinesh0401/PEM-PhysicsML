# PEM-PhysicsML

Can a physics-informed model predict the voltage of a single proton exchange membrane (PEM) electrolyzer cell more accurately than a calibrated physics baseline on later measurements?

## Phase 4 · PEM2 calibration

[Worked example and results in Tamil](PHASE4.md) · [Python](calibrate.py)

On Cycle 6, a simplified current-only curve had **21.12 mV MAE**. Reusing the previous sweep at matching steps gave **4.87 mV MAE**. These are exploratory validation results for one cell. The full Phase 2 model still needs operating conditions and active area.

## Phase 3 · Experimental readings

[Short Tamil notes](PHASE3.md) · [Data script](prepare_iv.py) · [Source and licence](https://doi.org/10.17632/93jz2rgy4d.2)

Run `python prepare_iv.py --download` once with curl available, then `python -m unittest`. Start with PEM2 in `data/processed/train.csv`. The data script uses amperes. The Phase 2 model needs current density, so check the active area before connecting them.

## Phase 2 · Single-cell electrochemistry

[Read the Tamil walkthrough and worked example](PHASE2.md) · [Model](physics.py) · [Tests](test_physics.py)

Run `python physics.py` and `python -m unittest -v` with Python 3.9+ from the repository root. The Phase 2 example itself uses only the standard library. At 1 A/cm², 25 °C and 1 bar per gas, the illustrative model gives **1.85262 V**. The parameters still need experimental calibration.

![Illustrative polarization curve and individual voltage components](polarization.svg)

## Phase 1 · Understand the target

An engineer comparing measured and expected cell voltage needs a reference at comparable operating conditions. Start with a fixed-temperature, fixed-pressure example. Input is current density (A/cm²). Target is measured cell voltage (V). Keep the target out of the predictor. A stack voltage needs separate treatment.

This teaching example uses invented coefficients. No experimental data, trained network or diagnostic threshold is included.

## Before training

Confirm dataset provenance, usage rights, timestamps, cell identity, active area, operating conditions and units. Split chronologically before fitting parameters. Compare physics, neural and hybrid models on the same held-out rows using MAE and RMSE in volts. Reserve the test set for final evaluation.

[Background on cell voltage and losses](https://www.mdpi.com/1996-1073/16/8/3379)

## Run locally with Python 3.9+

From the repository root, run the following commands. Phase 4 and its tests require NumPy. Skip the download when the processed CSVs already exist.

```sh
python -m pip install -r requirements.txt
python prepare_iv.py --download
python calibrate.py
python -m unittest -v
```

[Phase 1 · Tamil walkthrough and review questions](PHASE1.md)
