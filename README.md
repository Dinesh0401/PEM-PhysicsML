# PEM-PhysicsML

**Can the last voltage reading help predict the next one?**

At about 1 A, one PEM electrolyzer cell needed 1.688 V initially and 1.754 V by the eighth cycle. We tested five ways to estimate the next voltage.

[Try the app](https://pem-physicsml.streamlit.app/) · [Read the Python notebook with Tamil notes](PEM_Experiments.ipynb) · [Run in Colab](https://colab.research.google.com/github/Dinesh0401/PEM-PhysicsML/blob/main/PEM_Experiments.ipynb)

## Phases 8–10 · The previous reading helped

Across four cells, the lowest mean absolute error came from repeating the previous reading at the same sweep step. We updated the history before predicting each cycle from 3 through 8, with 30 measurements per cell per cycle. Each method made 720 predictions.

| Method | Average absolute error |
|---|---:|
| Last reading | **9.89 mV** |
| Curve fitted to the last sweep | 10.13 mV |
| Last reading + neural correction | 12.22 mV |
| Last curve + neural correction | 13.01 mV |
| Curve fitted to all past sweeps | 29.88 mV |

The notebook shows the five experiments, a check for leakage, and a separate replay of the original PEM2 scores. Run all cells with Python 3.12, NumPy, pandas, matplotlib and scikit-learn (tested with 1.8.0). The Streamlit app displays a summary. Its original PEM2 predictor below still uses the fixed Phase 5 models.

The [1,080 readings](sweeps.csv) come from [Nguyen, Sera, Gorji, Love & Walker (2026), Mendeley Data V2](https://doi.org/10.17632/93jz2rgy4d.2), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We combined the Phase 3 splits and kept steps 1–30. This is an exploratory comparison on previously inspected sweeps from one campaign. Voltage changes alone cannot establish a fault.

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
