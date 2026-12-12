# Phase 1 · ஒரு PEM cell எவ்வளவு voltage எடுக்கும்?

## 1. முதலில் machine என்ன செய்யுது?

PEM electrolyzer மின்சாரம் பயன்படுத்தி தண்ணீரை hydrogen மற்றும் oxygen ஆகப் பிரிக்கிறது. Anode பக்கம் oxygen உருவாகும். Protons membrane வழியா cathode பக்கம் போகும். அங்கே electrons உடன் சேர்ந்து hydrogen உருவாகும்.

நம்ம கேள்வி “இவ்வளவு current கொடுத்தா இந்த cell-க்கு எவ்வளவு voltage தேவைப்படும்?” இதை engineer ஒரு reference ஆகப் பயன்படுத்தலாம். Hydrogen production rate கணக்கிடுவது தனிக் கேள்வி.

## 2. Input எப்படி கிடைக்கும்?

Current மட்டும் தெரிந்தால் cell size தெரியாது. அதனால் active area-வால் divide பண்றோம்.

- Current I = 50 A
- Active area A = 50 cm²
- Current density j = I / A = 1 A/cm²

அதே 50 A-க்கு area 100 cm² என்றால் j = 0.5 A/cm². அதனால் src/linear_baseline.py-ல் predict_voltage() க்கு 50 என்று நேரடியாகக் கொடுக்கக்கூடாது. இந்த function ஏற்கெனவே கணக்கிட்ட j-ஐ வாங்கும்.

## 3. Estimate எப்படி வருது?

Real cell-ல reaction நடக்கத் தேவையான reversible voltage, reaction kinetics காரணமான activation loss, resistance காரணமான ohmic loss ஆகியவை முக்கியம். [Physics reference](https://www.mdpi.com/1996-1073/16/8/3379)

முதலில் ஒரு சிறிய operating range-ல் curve-ஐ straight line ஆக எடுத்துப் பழகுவோம். Temperature, pressure மாறவில்லை என்று வைத்துக்கொள்வோம்.

**V̂ = 1.50 + 0.20 × j**

1.50 V என்பது example intercept. அதை reversible voltage என்று எடுத்துக்கொள்ளக் கூடாது. 0.20 Ω·cm² என்பது example slope. இரண்டுமே கற்பனை மதிப்புகள். j ஒரு A/cm² அதிகரித்தால் estimate 0.20 V அதிகரிக்கும். Zero current, startup அல்லது வேறு conditions-க்கு இந்த approximation பயன்படுத்த வேண்டாம்.

## 4. Code-ஐ trace பண்ணுவோம்

Repo folder-ல் Windows terminal திறந்து `py -m src.linear_baseline` run பண்ணுங்க. இரண்டாவது row-ஐப் பாருங்க.

1. Loop-ல் j = 1.0, measured = 1.74 கிடைக்கும்.
2. predict_voltage(1.0) கணக்கு 1.50 + 0.20 × 1 = 1.70 V.
3. residual(1.74, 1.70) கணக்கு 1.74 − 1.70 = +0.04 V.
4. 1000-ஆல் பெருக்கினால் +40 mV. Actual voltage estimate-ஐ விட அதிகம்.

முதல் row-ல் −10 mV வருது. அங்கே model அதிகமா estimate பண்ணியிருக்கு. மூன்றாவது row-ல் இரண்டும் சமம். இந்த மூன்று readings-ம் synthetic.

## 5. எப்படி verify பண்றோம்?

`py -m unittest -v` run பண்ணுங்க. tests/test_linear_baseline.py-ல் 5 checks இருக்கு. Hand calculation, slope, residual sign, invalid current density, missing voltage. Decimal rounding காரணமாக assertAlmostEqual பயன்படுத்துறோம்.

**நீங்களே முயற்சி பண்ணுங்க.** j = 1.25 A/cm², measured = 1.72 V. முதலில் கையால் கணக்கிடுங்க.

<details><summary>விடை</summary>

Estimate = 1.75 V. Residual = −30 mV. Model 30 mV அதிகமா predict பண்ணியிருக்கு.

</details>

## 6. Review-ல் எப்படி சொல்லலாம்?

“I started with a single PEM cell. I used current density to estimate voltage under fixed conditions. Then I compared the estimate with a sample reading. The difference tells me how far the prediction was off. I verified the calculation using synthetic examples. The next step is to calibrate and evaluate it on experimental data.”

**Why not start with a neural network?** Simple baseline இருந்தால்தான் neural network அதைவிட எவ்வளவு improve ஆகுதுனு அளக்க முடியும்.

**Does +40 mV prove degradation?** இல்லை. Temperature change, sensor error அல்லது model approximation கூட காரணமாக இருக்கலாம். Comparable conditions-ல் repeated measurements தேவை.

**What comes next?** Dataset source, units, timestamps, cell vs stack, active area, temperature, pressure எல்லாம் verify பண்ணணும். பழைய data-வில் fit பண்ணி புது data-வில் evaluate பண்ணணும். Test data பார்த்து coefficients மாற்றக்கூடாது.
