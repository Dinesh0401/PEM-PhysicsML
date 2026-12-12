# PEM-PhysicsML

Can a physics-informed model predict the voltage of a single proton exchange membrane (PEM) electrolyzer cell more accurately than a calibrated physics baseline on later measurements?

## Phase 3 · Experimental readings

[Short Tamil notes](PHASE3.md) · [Data script](prepare_iv.py) · [Source and licence](https://doi.org/10.17632/93jz2rgy4d.2)

Run `python prepare_iv.py --download` once with curl available, then `python -m unittest`. Start with PEM2 in `data/processed/train.csv`. The data script uses amperes. The Phase 2 model needs current density, so check the active area before connecting them.

## Phase 2 · Single-cell electrochemistry

[Read the Tamil walkthrough and worked example](PHASE2.md) · [Model](physics.py) · [Tests](test_physics.py)

Run `python physics.py` and `python -m unittest -v` with Python 3.9+ from the repository root. No external packages are required. At 1 A/cm², 25 °C and 1 bar per gas, the illustrative model gives **1.85262 V**. The parameters still need experimental calibration.

![Illustrative polarization curve and individual voltage components](polarization.svg)

## Phase 1 · Understand the target

An engineer comparing measured and expected cell voltage needs a reference at comparable operating conditions. Start with a fixed-temperature, fixed-pressure example. Input is current density (A/cm²). Target is measured cell voltage (V). Keep the target out of the predictor. A stack voltage needs separate treatment.

This teaching example uses invented coefficients. No experimental data, trained network or diagnostic threshold is included.

## Before training

Confirm dataset provenance, usage rights, timestamps, cell identity, active area, operating conditions and units. Split chronologically before fitting parameters. Compare physics, neural and hybrid models on the same held-out rows using MAE and RMSE in volts. Reserve the test set for final evaluation.

[Background on cell voltage and losses](https://www.mdpi.com/1996-1073/16/8/3379)

## Run locally with Python 3.9+

From the repository root, run `python pem.py` and then `python -m unittest -v`. Only the standard library is needed.

[Phase 1 · Tamil walkthrough and review questions](PHASE1.md)
