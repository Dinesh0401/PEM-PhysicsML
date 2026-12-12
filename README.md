# PEM-PhysicsML

Can a physics-informed model predict the voltage of a single proton exchange membrane (PEM) electrolyzer cell more accurately than a calibrated physics baseline on later measurements?

## Phase 1 · Understand the target

An engineer comparing measured and expected cell voltage needs a reference at comparable operating conditions. Start with a fixed-temperature, fixed-pressure example. Input is current density (A/cm²). Target is measured cell voltage (V). Keep the target out of the predictor. A stack voltage needs separate treatment.

This teaching example uses invented coefficients. No experimental data, trained network or diagnostic threshold is included.

## Before training

Confirm dataset provenance, usage rights, timestamps, cell identity, active area, operating conditions and units. Split chronologically before fitting parameters. Compare physics, neural and hybrid models on the same held-out rows using MAE and RMSE in volts. Reserve the test set for final evaluation.

[Background on cell voltage and losses](https://www.mdpi.com/1996-1073/16/8/3379)

## Run locally with Python 3.9+

From the repository root, run `python pem.py` and then `python -m unittest -v`. Only the standard library is needed.

[Phase 1 · Tamil walkthrough and review questions](PHASE1.md)
