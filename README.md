# PEM-PhysicsML

Can a physics-informed model predict the voltage of a single proton exchange membrane (PEM) electrolyzer cell more accurately than a calibrated physics baseline on later measurements?

## Phase 7 · Run the voltage explorer

[Dashboard screenshot](preview.png) · [Tamil walkthrough and Windows setup](PHASE7.md) · [Streamlit code](app.py)

From the repository root, use Python 3.12 in a virtual environment.

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Start at Cycle 7, step 21 or enter a custom current from 0.1 to 3 A. The app loads the bundled PEM2 model snapshot and the 60 recorded test points. No dataset download or training is required. Local retraining leaves the demo snapshot unchanged.

![PEM2 voltage explorer showing the three model predictions and measured voltage](preview.png)

## Phases 5 and 6 · Neural networks and test results

[Training walkthrough in Tamil](PHASE5.md) · [Comparison in Tamil](PHASE6.md) · [60 predictions](pem2_results.csv)

For PEM2, the simplified physics-informed network scored **41.015 mV MAE** on Cycles 7 and 8. The plain network scored **41.023 mV** and the calibrated curve **41.021 mV**. These differences were small. With access to the prior sweep, repeating Cycle 6 by step scored **19.946 mV**. The current-only models all underestimated the later voltages.

![PEM2 prediction error on Cycles 7 and 8](comparison.svg)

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

## Reproduce training and evaluation with Python 3.12

From the repository root, run the following commands. The full test suite also imports the Streamlit app. Skip the download when the processed CSVs already exist.

```sh
python -m pip install -r requirements.txt
python prepare_iv.py --download
python calibrate.py
python networks.py
python compare.py
python -m unittest -v
```

[Phase 1 · Tamil walkthrough and review questions](PHASE1.md)
