# PEM-PhysicsML

**Can the last voltage reading help predict the next one?**

[**Launch live demo**](https://pem-physicsml.streamlit.app/) · [**Experiments Notebook**](notebooks/Experiments.ipynb) · [**Run in Colab**](https://colab.research.google.com/github/Dinesh0401/PEM-PhysicsML/blob/main/notebooks/Experiments.ipynb) · [Screenshots](docs/screenshots/) · [**Technical project review**](docs/PROJECT_REVIEW.md)

A proton exchange membrane (PEM) electrolyzer uses electricity to split water into hydrogen and oxygen. At about 1 A, the same cell needed **1.688 V** at the start of the study and **1.754 V** by cycle 8. We compared five ways to predict the next voltage at a similar current.

[![Open the live PEM2 voltage explorer with three predictions, a measured voltage and signed errors](docs/screenshots/voltage-explorer.png)](https://pem-physicsml.streamlit.app/)

## Try it in 30 seconds

1. Open the [live app](https://pem-physicsml.streamlit.app/) and expand **See how the voltage changed**. Follow the readings at about 1 A.
2. Select **Cycle 7, step 21**. The measured voltage was 1.75451 V. The physics-informed network predicted 1.72454 V, about 30 mV low.
3. Switch to **Custom current** and enter 1 A. Turn on **Zoom in on model differences** to see where the three curves disagree.

[History graph](docs/screenshots/voltage-history.png) · [Model differences](docs/screenshots/model-differences.png) · [Custom current](docs/screenshots/custom-current.png) · [Mobile view](docs/screenshots/mobile.png)

## What worked best?

**Repeating the previous reading had the lowest average error, 9.89 mV.** For each cell, we used the readings available before the next cycle. Each method made 720 predictions across four cells, six cycles and 30 steps per cycle. Lower mean absolute error (MAE) is better.

| Next-cycle prediction method | MAE |
|---|---:|
| Previous reading at the same step | **9.89 mV** |
| Curve fitted to the previous sweep | 10.13 mV |
| Previous reading + neural correction | 12.22 mV |
| Previous curve + neural correction | 13.01 mV |
| Curve fitted to all earlier sweeps | 29.88 mV |

The [Experiments Notebook](notebooks/Experiments.ipynb) includes the Python code, charts, and experimental results. These are repeated measurements from one campaign. Voltage alone cannot establish the cause of a change.

### Why the app also shows three fixed models

The original [PEM2 comparison](docs/PROJECT_REVIEW.md#6-experiment-a--fixed-current-only-models) asks how well current alone predicts voltage. It keeps the models fixed for cycles 7 and 8. The simplified physics curve, plain neural network and physics-informed network each averaged about 41 mV error. Reusing cycle 6 gave 19.95 mV. The four-cell experiment above updates history after each cycle, so its scores answer a different question.

## Find a file

| Folder | Contents |
|---|---|
| [notebooks/](notebooks/) | Executed notebook and its Python dependencies |
| [src/](src/) | Voltage equations, data preparation, calibration, training and evaluation |
| [tests/](tests/) | Unit tests, training checks and Streamlit interaction tests |
| [data/](data/) | [1,080 measured readings](data/sweeps.csv) and [60 PEM2 predictions](data/pem2_results.csv) |
| [models/](models/) | Trained weights and scaling parameters used by the demo |
| [docs/](docs/) | [Technical project review](docs/PROJECT_REVIEW.md), [charts](docs/figures/) and [screenshots](docs/screenshots/) |

## Run locally

Use Python 3.12 in a virtual environment. Run these commands from the repository root. The [Streamlit entry point](app.py) loads the bundled model and CSV files immediately.

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

[Reproduction guide](docs/PROJECT_REVIEW.md#10-reproducibility) · [Open the notebook in Colab](https://colab.research.google.com/github/Dinesh0401/PEM-PhysicsML/blob/main/notebooks/Experiments.ipynb)

<details>
<summary>Run the notebook locally, run tests or reproduce the fixed PEM2 models</summary>

Install the notebook dependencies and select that environment in your Jupyter editor. Open `notebooks/Experiments.ipynb` and choose **Run All**. Its input files are included.

```sh
python -m pip install -r notebooks/requirements.txt
python -m unittest discover -s tests -v
```

For a full rebuild, the data preparation command uses curl to download the original archive once and verify its SHA-256. Omit `--download` if the archive is already present. Generated files stay under `data/processed/`. Retraining leaves the bundled demo weights unchanged.

```sh
python -m src.prepare_data --download
python -m src.calibrate_curve
python -m src.neural_models
python -m src.evaluate_models
```

</details>

## Data credit

[Nguyen, Sera, Gorji, Love & Walker (2026), Mendeley Data V2](https://doi.org/10.17632/93jz2rgy4d.2) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We selected the first 30 descending steps of each sweep and added model predictions. The full electrochemical example uses illustrative parameters because active area, temperature and gas partial pressures remain unverified.
