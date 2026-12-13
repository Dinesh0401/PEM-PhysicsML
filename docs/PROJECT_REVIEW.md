# PEM-PhysicsML — Technical Project Review

**Dinesh S J | Physics-informed machine learning | Research prototype**

[Live application](https://pem-physicsml.streamlit.app/) · [Executed experiments notebook](../notebooks/Experiments.ipynb) · [Repository overview](../README.md)

## 1. Executive summary

This project investigates voltage prediction for proton exchange membrane (PEM) electrolyzers using experimental measurements, simplified physics, neural networks and historical observations. It is motivated by hydrogen infrastructure condition monitoring, not by direct equipment control or a validated failure forecast.

In the original fixed-model PEM2 experiment, the physics curve, conventional neural network and slope-constrained physics-informed network each achieved approximately 41 mV test MAE. Reusing the last pre-test sweep reduced MAE to 19.946 mV. In a separate four-cell rolling experiment, the previous reading at the corresponding sweep step achieved the lowest overall MAE of 9.893 mV. Recent measured voltage was more informative than increasing model complexity under the evaluated conditions.

## 2. Problem definition

PEM electrolysis uses electrical energy to split water into hydrogen and oxygen. At approximately the same current, voltage can change across measurement sessions. For PEM2 at step 21, the initial measurement was 1.68825 V at 1.00244 A; cycle 8 required approximately 1.754 V. At comparable current, higher voltage implies higher electrical power (P = IV).

The research question is whether current-only models can predict later voltage measurements and whether preceding observations improve next-cycle predictions. Voltage variation alone does not establish degradation, its cause, remaining useful life or a maintenance action.

## 3. Data engineering

The measured current–voltage curves are from [Nguyen, Sera, Gorji, Love & Walker (2026), Mendeley Data V2](https://doi.org/10.17632/93jz2rgy4d.2), under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The 1,000-hour study includes 36 IV files (four cells, nine sessions each). The project excludes the authors' fitted parameters and continuous logs.

The [preparation module](../src/prepare_data.py) verifies the source archive using SHA-256, validates headers, rejects invalid values, excludes idle step zero and averages repeated observations within each step. Of 721,439 raw rows, 216 idle rows were excluded and 107 repeated active rows merged, yielding 721,116 active step values. The common descending segment (steps 1–30) was selected to avoid overweighting very low-current observations. This produces [1,080 measurements](../data/sweeps.csv), 270 per cell. Selection was informed by the campaign structure and current ranges, so this is exploratory evaluation.

| Field | Meaning |
|---|---|
| cell | PEM1–PEM4 |
| cycle | Ordered session, 0–8 |
| step | Sweep reading index, 1–30; not elapsed time |
| current_A | Measured current in amperes |
| voltage_V | Measured voltage in volts |

The notebook checks row counts, unique cell/cycle/step keys, expected cells and cycle/step sets, finite values and positive currents.

## 4. System architecture

```mermaid
flowchart TD
    A[Experimental IV curves] --> B[Archive verification and data preparation]
    B --> C[Validated sweep measurements]
    C --> D[Fixed PEM2 experiment]
    C --> E[Four-cell rolling notebook]
    D --> F[Physics curve / NN / PINN]
    F --> G[Fixed test evaluation]
    F --> H[Bundled model snapshot]
    H --> I[Streamlit voltage explorer]
    G --> J[Recorded test measurements and predictions]
    J --> I
    E --> K[Historical features and five methods]
    K --> L[Rolling metrics and leakage check]
    L --> M[Research findings]
```

The app consumes the original fixed-model weights and recorded PEM2 measurements. It summarizes the rolling experiment but does not serve its five methods as interactive predictors.

| Component | Responsibility |
|---|---|
| [src/linear_baseline.py](../src/linear_baseline.py) | Illustrative linear current-density model |
| [src/electrochemistry.py](../src/electrochemistry.py) | Illustrative reversible, activation and ohmic voltage terms |
| [src/prepare_data.py](../src/prepare_data.py) | Source verification, aggregation, chronological partitions |
| [src/calibrate_curve.py](../src/calibrate_curve.py) | Least-squares calibration and validation |
| [src/neural_models.py](../src/neural_models.py) | NumPy network training, slope penalty and inference |
| [src/evaluate_models.py](../src/evaluate_models.py) | Fixed-model test metrics and predictions |
| [Experiments.ipynb](../notebooks/Experiments.ipynb) | Historical features, residual learning and rolling evaluation |
| [app.py](../app.py) | Streamlit interface and Altair visualization |
| [tests/](../tests/) | Data, physics, training and application checks |

## 5. Physics formulation

The illustrative steady-state single-cell electrochemical model decomposes voltage into reversible potential, activation losses and ohmic losses:

```text
V_cell = E_rev + eta_anode + eta_cathode + eta_ohmic
j = I / A
eta_ohmic = j * ASR
```

The reversible term uses a Gibbs-energy reference and Nernst pressure correction; activation terms use an inverse hyperbolic sine approximation. The illustrative parameters are not calibrated properties of the experimental cells. At 1 A/cm² and the illustrative defaults, the components sum to approximately 1.853 V. See the [physics component figure](figures/polarization.svg).

Active area, temperature and gas partial pressures remain unverified in the experimental data. Accordingly, the calibrated model uses current in amperes, not current density:

```text
V_hat(I) = a + b * ln(I / 1 A) + r * I
dV_hat/dI = b / I + r
```

NumPy least squares estimates coefficients on 180 PEM2 training readings: a = 1.622582 V, b = 0.042832 V and r = 0.103620 ohm. These are empirical fitted coefficients, not independently identified material properties. The logarithm requires positive current; the exploratory range is approximately 0.1–3 A.

## 6. Experiment A — Fixed current-only models

| Partition | Cycles | PEM2 readings |
|---|---|---:|
| Training | 0–5 | 180 |
| Validation | 6 | 30 |
| Test | 7–8 | 60 |

The conventional NN and physics-informed NN share a one-input, eight-tanh-unit, one-linear-output architecture (25 trainable parameters). The implementation uses NumPy, manually calculated gradients, full-batch Adam, 2,500 updates per run, learning rate 0.01 and paired seeds 0, 1 and 2. Predictions are averaged across seeds; input and target standardization use training statistics only.

The conventional NN minimizes standardized voltage MSE. The physics-informed NN additionally penalizes the difference between its slope and the fitted physics-curve slope at 64 grid points. The target slope is scaled by the ratio of training current and voltage standard deviations. The penalty weight is 0.1 (zero for the conventional NN). This is a simplified slope-constrained PINN, not enforcement of the full electrochemical equations.

| Method | Validation MAE (mV) | Test MAE (mV) | Test RMSE (mV) |
|---|---:|---:|---:|
| Physics curve | 21.119 | 41.021 | 43.894 |
| Conventional NN | 21.116 | 41.023 | 43.942 |
| Physics-informed NN | 21.108 | 41.015 | 43.835 |
| Repeat cycle 6 | — | **19.946** | **22.222** |

For both test cycles, the repeat baseline uses cycle 6 without updating. It requires earlier measurements, unlike the three current-only predictors. The approximately 0.008 mV MAE difference between NN and PINN does not support a meaningful physics-penalty improvement claim. See [fixed test predictions](../data/pem2_results.csv) and [comparison figure](figures/comparison.svg).

## 7. Experiment B — Four-cell rolling prediction

The notebook creates previous-voltage and recent-voltage-change features within each cell and sweep step. Neural correction also uses current and cycle index.

Five methods are evaluated: a curve fitted to all earlier sweeps, a curve fitted to the preceding sweep, the previous reading, a neural correction of the previous reading, and a neural correction of the preceding curve. Correction networks use scikit-learn StandardScaler and MLPRegressor (four tanh hidden units, L-BFGS, alpha 1.0, random state 42). They predict scaled residuals rather than the entire voltage. They are separate from the original NumPy PINN.

For each cell and evaluation cycle 3–8, training uses earlier cycles only. Once a cycle has been observed, it becomes available for subsequent forecasts. Each method produces 720 predictions (4 cells × 6 cycles × 30 steps).

| Method | MAE (mV) | RMSE (mV) | Signed bias (mV) |
|---|---:|---:|---:|
| Previous reading | **9.893** | **15.810** | 9.313 |
| Previous sweep curve | 10.126 | 16.304 | 9.336 |
| Previous reading + NN | 12.218 | 17.917 | 1.340 |
| Previous curve + NN | 13.010 | 18.879 | 1.416 |
| All earlier sweeps curve | 29.875 | 37.385 | 29.875 |

MAE is mean absolute error; RMSE emphasizes larger errors. Signed bias is measured minus predicted, so positive means underprediction. The previous-reading method reduces MAE by approximately 66.9% relative to the all-earlier-sweeps curve. Neural correction reduces signed bias but not aggregate MAE or RMSE compared with the previous-reading baseline.

| Cell | All past curve | Last curve | Last reading | History NN | Curve + NN |
|---|---:|---:|---:|---:|---:|
| PEM1 | 30.00 | 11.32 | 11.25 | **9.51** | 10.40 |
| PEM2 | 25.88 | 7.94 | **7.27** | 15.19 | 16.49 |
| PEM3 | 29.36 | 7.65 | **7.58** | 9.92 | 10.45 |
| PEM4 | 34.26 | 13.58 | **13.47** | 14.26 | 14.70 |

All entries are MAE in mV. The best method varies by cell and sweep; history NN wins 10 of 24 individual sweeps despite higher aggregate MAE. The fixed and rolling experiments answer different questions and their scores should not be compared as though the test protocols were identical.

## 8. Reliability and testing

- Chronological partitioning preserves sessions; rolling features use previous observations within the same cell and step.
- The notebook's targeted leakage test adds 0.5 V to PEM2 cycle-7 and future voltage labels, confirming all five methods' 30 cycle-7 predictions remain unchanged to absolute tolerance 1e-12.
- Repository tests cover preparation, voltage equations, calibration, neural training and app interactions. Run the supplied test command to verify the current environment. The targeted leakage test is not proof against every possible leakage pathway.

## 9. Interactive research application

The [Streamlit voltage explorer](https://pem-physicsml.streamlit.app/) loads bundled [JSON model weights](../models/pem2_weights.json) and [PEM2 test results](../data/pem2_results.csv). It supports recorded readings from cycles 7–8, sweep-step selection, custom current (0.1–3 A), optional measured voltage, signed errors and model-difference visualization.

![PEM2 voltage explorer](screenshots/voltage-explorer.png)

For cycle 7, step 21, the measured current is 1.00294 A and voltage is 1.75451 V. The fixed physics curve, NN and PINN predict approximately 1.72663 V, 1.72547 V and 1.72454 V, respectively. These illustrate underprediction, not a diagnosed fault. Custom-current mode shows errors only if a measured voltage is supplied.

The interface is read-only with respect to equipment. No live plant telemetry, control-loop integration, safety action, alarm validation or automated maintenance decision is implemented.

## 10. Reproducibility

Run from the repository root in a Python 3.12 virtual environment.

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Notebook dependencies and tests:

```sh
python -m pip install -r notebooks/requirements.txt
python -m unittest discover -s tests -v
```

Open [Experiments.ipynb](../notebooks/Experiments.ipynb) and choose Run All, or [open in Colab](https://colab.research.google.com/github/Dinesh0401/PEM-PhysicsML/blob/main/notebooks/Experiments.ipynb).

Rebuild the original fixed models from the source archive (requires curl):

```sh
python -m src.prepare_data --download
python -m src.calibrate_curve
python -m src.neural_models
python -m src.evaluate_models
```

Omit the download flag if the verified archive is already present. Generated outputs stay under data/processed/. Retraining does not automatically replace the bundled demo snapshot.

## 11. Limitations and future work

The results use repeated measurements from one experimental campaign, a selected sweep segment and four cells. The original models use current alone; rolling methods require comparable historical readings. Matching sweep steps does not guarantee identical current. The physics constraint is a simplified approximation and does not establish material parameter identifiability.

Future work should independently validate on additional cells and campaigns, verify operating conditions (temperature, pressure and active area), quantify uncertainty, evaluate missing or irregular historical measurements, and investigate condition indicators against independently established degradation or maintenance evidence. Operational integration and safety validation would be separate work.

## 12. Conclusion

PEM-PhysicsML demonstrates a reproducible workflow from experimental data preparation and physics-based modelling to neural training, comparative evaluation and a working research interface. The key finding is that recent observations materially improve this particular next-cycle prediction task, without requiring additional model complexity. This is a foundation for further investigation rather than an industrial predictive-maintenance product.

## References

- [Nguyen, Sera, Gorji, Love & Walker (2026). Mendeley Data V2.](https://doi.org/10.17632/93jz2rgy4d.2) CC BY 4.0; selected sweep steps, fitted predictions and metrics are project-derived.
- [Energies, 16 (2023), 3379, section 3.1.4, equations 21–25.](https://doi.org/10.3390/en16083379) Electrochemical voltage decomposition.
- [Technical University of Munich, PEM water electrolysis, section 2.](https://mediatum.ub.tum.de/doc/1463630/document.pdf#page=24) Thermodynamics background.
- [Background on activation and resistance.](https://doi.org/10.1007/s41918-025-00256-x)

*Numerical results are the repository's recorded experiment outputs, not a new experimental run or independent industrial validation.*
