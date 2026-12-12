# Phase 7 · PEM2 Voltage Explorer

**Goal** · ஒரு current value கொடுத்தால் மூன்று models-ம் எவ்வளவு voltage predict பண்ணுதுன்னு பார்க்கலாம். Measured voltage இருந்தால் error-ஐயும் பார்க்கலாம்.

## 1. Windows-ல் run பண்ணுவது

Python 3.12 உடன் project folder-ல் PowerShell திறங்க. முதல் முறை மட்டும் environment உருவாக்கி dependencies install பண்ணுங்க.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

App திறக்க இந்த command மட்டும் போதும்.

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Terminal காட்டும் Local URL-ஐ browser-ல் திறங்க. நிறுத்த Ctrl+C அழுத்துங்க.

## 2. ஒரு recorded reading எடுத்துப் பார்ப்போம்

**Recorded reading → Cycle 7 → Step 21** தேர்வு பண்ணுங்க. Current 1.00294 A, measured voltage 1.75451 V.

| Model | Prediction | Measured − predicted |
|---|---:|---:|
| Physics curve | 1.72663 V | +27.87 mV |
| Neural network | 1.72547 V | +29.04 mV |
| Physics-informed NN | 1.72454 V | +29.97 mV |

PINN கணக்கு சுமார் (1.75451 − 1.72454) × 1000 = +29.97 mV. Positive என்றால் prediction குறைவு. App full precision-ல் கணக்கிட்டு display-க்கு round பண்ணும்.

![Recorded reading in the Streamlit dashboard](screenshots/voltage-explorer.png)

## 3. Custom current முயற்சி பண்ணுங்க

**Custom current** தேர்வு செய்து 1 A கொடுங்க. Curve 1.72620 V, NN 1.72501 V, PINN 1.72408 V வரும். Measured voltage காலியாக இருந்தால் error காட்டாது. பயிற்சிக்கு 1.70000 V கொடுத்தால் curve error −26.20 mV. இது நீங்க கொடுத்த example value.

**Zoom in on model differences** switch போட்டால் physics curve zero reference ஆகும். ஒரு model physics curve-ஐ விட எவ்வளவு அதிகமாக அல்லது குறைவாக predict பண்ணுது என்பதை mV-ல் பார்க்கலாம். Measured error cards மேலே மாறாது.

**How to read these results** திறந்து 60 test readings மற்றும் predictions-ஐ CSV ஆக download பண்ணலாம்.

## 4. Code எப்படி வேலை செய்கிறது?

1. [app.py](../app.py) saved weights-ஐ [pem2_weights.json](../models/pem2_weights.json) file-லிருந்து படிக்கிறது. இந்த snapshot Phase 5-ன் curve coefficients, scaling, மூன்று seeds-ன் NN மற்றும் PINN parameters வைத்திருக்கும்.
2. [neural_models.py](../src/neural_models.py) உள்ள predict function current-ஐ வைத்து predictions கணக்கிடுகிறது. Recorded readings-க்கு [pem2_results.csv](../data/pem2_results.csv) measured voltage கொடுக்கிறது. அந்த voltage model input-க்கு போகாது.
3. App fixed Phase 6 results-ஐ reproduce பண்ணும். Local training மறுபடியும் run பண்ணினாலும் இந்த snapshot தானாக மாறாது. Dataset download, retraining எதுவும் demo-க்கு தேவையில்லை.

**Review answer** · “I built a Streamlit app to compare three voltage predictions for one PEM cell. A user can inspect a recorded sweep or enter a current. If a measurement is available, the app shows the signed prediction error. On the two test sweeps, repeating the prior sweep was more accurate than any of the current-only models.”

**Scope** · PEM2 மட்டும், சுமார் 0.1–3 A. இது ஒரு research demo. Active area, temperature மற்றும் gas pressures verify ஆகவில்லை. [Phase 6 comparison](06-model-comparison.md) முழு முடிவுகளைக் காட்டுகிறது.
