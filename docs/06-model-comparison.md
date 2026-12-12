# Phase 6 · எந்த model அடுத்த இரண்டு sweeps-ல் சரியாக predict பண்ணியது?

[Comparison code](../src/evaluate_models.py) · [60 predictions](../data/pem2_results.csv) · [Training notes](05-neural-networks.md)

## 1. Comparison எப்படி பண்ணினோம்?

Cycles 7, 8-ல் தலா 30 PEM2 readings. Phase 5 weights-ஐ மாற்றாமல் இரண்டு cycles-க்கும் predict பண்ணினோம். Current-only methods மூன்றும் Initial முதல் Cycle 5 வரை fit செய்யப்பட்டவை.

**Repeat Cycle 6** என்றால் Cycle 7, step 21-க்கு Cycle 6, step 21 voltage-ஐ predict பண்ணுவோம். Cycle 8-க்கும் அதே Cycle 6 value. இந்த reference-க்கு recent voltage கிடைக்கும். மற்ற மூன்றுக்கும் current மட்டுமே input. Step ஒரே எண்ணாக இருந்தாலும் measured current சிறிது மாறலாம்.

## 2. Test results

| Method | Cycle 7 MAE | Cycle 8 MAE | Overall MAE | Overall RMSE |
|---|---:|---:|---:|---:|
| Phase 4 curve | 40.193 | 41.848 | 41.021 | 43.894 |
| Plain NN | 40.198 | 41.848 | 41.023 | 43.942 |
| PINN | 40.187 | 41.842 | 41.015 | 43.835 |
| Repeat Cycle 6 | **19.090** | **20.801** | **19.946** | **22.222** |

All values in mV. MAE என்பது absolute error-ன் average. RMSE பெரிய errors-க்கு அதிக weight கொடுக்கும். Overall RMSE எல்லா 60 squared errors-ஐயும் சேர்த்துக் கணக்கிட்டது.

![Test error and PINN underprediction by current](figures/comparison.svg)

## 3. ஒரு reading கையால் பார்ப்போம்

Cycle 7, step 21. Current 1.00294 A. Actual 1.75451 V.

- PINN prediction 1.72454 V. Error ≈ +29.97 mV.
- Cycle 6 reference 1.73935 V. Error ≈ +15.16 mV.

Graph-ல் வலது பக்கம் இரண்டு lines-ம் zero-க்கு மேலே இருக்கு. PINN எல்லா 60 points-லும் குறைவாக predict பண்ணியது. Current அதிகமாகும் பகுதியில் error பொதுவாக அதிகமாகுது.

## 4. என்ன கற்றுக்கொண்டோம்?

PINN-க்கும் plain NN-க்கும் MAE வித்தியாசம் சுமார் 0.008 mV. தனித்தனி runs-ல் PINN MAE 41.003 முதல் 41.022 mV வரை மாறியது. இந்த experiment மட்டும் வைத்து physics penalty பெரிய improvement கொடுத்ததாகச் சொல்ல முடியாது.

ஒரே current-க்கு வெவ்வேறு sessions-ல் voltage மாறலாம். Current மட்டும் பார்க்கும் model அந்த மாற்றத்தைப் பிரித்தறிய முடியாது. இந்த இரண்டு sweeps-ல் recent reading உதவியது. ஒரு cell மற்றும் இரண்டு sessions மட்டுமே. இதை வைத்து degradation-ஐ உறுதி செய்ய முடியாது. Phase 3-ல் எல்லா sessions-ன் structure மற்றும் ranges பார்த்து common sweep தேர்ந்தெடுத்ததால் இது exploratory evaluation.

## 5. Reproduce

Phase 5 முடிந்ததும் `py -m src.evaluate_models` run பண்ணுங்க. `data/processed/pem2_scores.csv`-ல் metrics, `data/processed/pem2_test_predictions.csv`-ல் raw predictions கிடைக்கும். GitHub-ல் உள்ள [results](../data/pem2_results.csv) 8 decimal places-க்கு rounded. `py -m unittest -v` மூலம் gradient மற்றும் split checks run பண்ணலாம்.

**Review answer** · “On two later sweeps, adding the physics loss barely changed the error. Repeating the last available sweep was more accurate when prior measurements were available. The current-only networks underestimated voltage at every test point.”

These notes, chart and CSV use measurements from [Nguyen, Sera, Gorji, Love & Walker (2026), Mendeley Data V2](https://doi.org/10.17632/93jz2rgy4d.2), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We selected PEM2 steps 1–30, added predictions and calculated errors.
