# Phase 4 · PEM2 voltage prediction

**கேள்வி** · பழைய 6 sessions-ல் current, voltage பார்த்து அடுத்த session-ன் voltage predict பண்ண முடியுமா?

## 1. ஒரு cell, ஒரு input

[Phase 3 data](03-data-preparation.md) லிருந்து PEM2 மட்டும் எடுத்தோம். Initial முதல் Cycle 5 வரை 180 readings வைத்து fit பண்ணினோம். Cycle 6-ன் 30 readings வைத்து check பண்ணினோம். இந்த script Cycles 7–8-ஐ படிக்காது.

Current I amperes-ல் இருக்கு. Phase 2-ன் current density-க்கு active area தேவை. Area, temperature, gas partial pressures உறுதியாகாததால் இங்கே current மட்டும் பயன்படுத்துறோம்.

## 2. Calibration என்றால் என்ன?

Observed voltage-க்கும் prediction-க்கும் உள்ள differences-ஐ square பண்ணிக் கூட்டுறோம். அந்த sum குறைவாக வரும்படி NumPy least squares மூன்று coefficients-ஐ தேர்வு செய்யும்.

$$\hat V = a + b\ln(I / 1\,\mathrm{A}) + rI$$

| Term | Fit | பொருள் |
|---|---:|---|
| a | 1.622582 V | Constant offset |
| b | 0.042832 V | Current கூடும்போது curve எப்படி வளையும் |
| r | 0.103620 Ω | Current-க்கு நேராக அதிகரிக்கும் பகுதி |

**1 A எடுத்தால்** ln(1) = 0. எனவே 1.622582 + 0.103620 = **1.726202 V**.

[Phase 2](02-electrochemistry.md) asinh term-க்கு large argument-ல் asinh(x) ≈ ln(2x). ஒரே cell-ல் area constant என்றால் log term-ன் area contribution-ஐ offset-ல் சேர்க்கலாம். Ohmic term j × ASR = I × (ASR / area). இதை வைத்து ஒரு simplified curve எடுத்தோம். இந்த approximation முழு range-லும் சரியாக இருக்குமா என்பது தெரியாது. Fitted coefficients மூலம் தனியாக reversible voltage, membrane resistance அல்லது electrode properties கண்டுபிடிக்க முடியாது. சுமார் 0.1–3 A வரையிலான PEM2 sweep-க்கு மட்டும் பயன்படுத்துங்க. I = 0-ல் logarithm வரையறுக்கப்படவில்லை.

## 3. Cycle 6 result

| Step | Current (A) | Measured (V) | Predicted (V) | Measured − predicted (mV) |
|---:|---:|---:|---:|---:|
| 1 | 3.00026 | 2.00784 | 1.98053 | +27.31 |
| 11 | 2.00085 | 1.88485 | 1.85962 | +25.24 |
| 21 | 0.99904 | 1.73935 | 1.72606 | +13.29 |
| 26 | 0.49788 | 1.65729 | 1.64430 | +12.98 |
| 30 | 0.10096 | 1.55097 | 1.53483 | +16.14 |

Step 21-ல் (1.73935 − 1.72606) × 1000 = **+13.29 mV**. Positive sign என்றால் model குறைவாக predict பண்ணியிருக்கு.

| Method on the same 30 validation points | MAE (mV) | RMSE (mV) |
|---|---:|---:|
| Fitted current-only curve | 21.12 | 22.24 |
| Copy Cycle 5 voltage at matching step | 4.87 | 5.07 |

MAE என்பது error-ன் sign-ஐ நீக்கி எடுத்த average. RMSE பெரிய errors-க்கு அதிக weight கொடுக்கும். Curve எல்லா 30 points-லும் குறைவாக predict பண்ணியது. முந்தைய session reading கிடைத்தால் அதே step-ஐப் பயன்படுத்துவது இங்கே சிறப்பாக இருந்தது. இரண்டு sessions-லும் அந்த step-ன் current சிறிது மாறலாம். Current-only model-க்கு பழைய voltage input கிடையாது. ஒரே validation session வைத்து degradation-ஐ நிரூபிக்க முடியாது.

## 4. Run

```powershell
py -m pip install -r requirements.txt
py -m src.prepare_data --download
py -m src.calibrate_curve
py -m unittest
```

Phase 3 CSVs இருந்தால் download command skip பண்ணுங்க. Raw ZIP மட்டும் இருந்தால் `py -m src.prepare_data` போதும். எல்லா 30 predictions-ம் `data/processed/pem2_validation.csv`-ல் இருக்கும்.

**Review answer** · “I fitted a three-parameter curve to 180 PEM2 readings. On the next sweep, it underestimated voltage by 21.12 mV on average. Reusing the previous sweep gave a smaller error of 4.87 mV, so I would keep that comparison for future models.”

Derived from [Nguyen, Sera, Gorji, Love & Walker (2026), Mendeley Data V2](https://doi.org/10.17632/93jz2rgy4d.2), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We selected the common sweep, fitted the curve and rounded the displayed values. [Background on activation and resistance](https://doi.org/10.1007/s41918-025-00256-x).
