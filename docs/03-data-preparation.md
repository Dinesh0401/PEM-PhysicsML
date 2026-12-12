# Phase 3 · ஒரு real reading படிப்போம்

**Goal** · Current கொடுத்தால் ஒரு PEM cell-ன் voltage எவ்வளவு வரும்? முதலில் PEM2 என்ற ஒரு cell எடுத்துக்கலாம். இந்த cell-ஐ pure DC condition-ல் study பண்ணியிருக்காங்க.

## 1. Data எங்கிருந்து வந்தது?

[Nguyen, Sera, Gorji, Love & Walker (2026), Mendeley Data V2](https://doi.org/10.17632/93jz2rgy4d.2) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). 1,000-hour study. 4 cells × 9 sessions = 36 IV files. We use measured IV curves only. The authors' fitted parameters and continuous logs are excluded.

## 2. ஒரு row எப்படி படிக்கணும்?

PEM2, Initial, step 21-ல் current **1.00244 A**, measured voltage **1.68825 V**. Current input. Voltage target. Step 21 என்பது reading index. அது time in seconds கிடையாது.

## 3. எப்படி clean பண்ணினோம்?

- 721,439 raw rows. Step 0 idle என்பதால் 216 rows நீக்கினோம்.
- ஒரே cell, session, step-ல் repeated values இருந்தால் source README படி average பண்ணினோம். 107 extra rows merge ஆனதால் 721,116 step values கிடைத்தன.
- 721,223 active rows-ல் 575,829 readings 0.05 A-க்கும் கீழே. அவை training-ல் அதிக weight பெறாமல் இருக்க, எல்லா sessions-லும் current குறையும் steps 1–30 மட்டும் ஒரு சிறிய exploratory dataset-ஆ எடுத்தோம். Step 31 சில cells-ல் திரும்ப உயருது. Full step averages தனியாக இருக்கும்.

## 4. ஏன் random split செய்யவில்லை?

ஒரே session-ன் readings train, test இரண்டிலும் வந்தால் model-க்கு test சுலபமாகிவிடும். பழைய sessions-ல் கற்றுக்கொண்டு புது sessions-ல் பார்க்கணும்.

| Sessions | Use | PEM2 மட்டும் | All cells |
|---|---|---:|---:|
| Initial, 1–5 | Train | 180 | 720 |
| 6 | Validation | 30 | 120 |
| 7–8 | Test | 60 | 240 |

Split session order-ஐப் பயன்படுத்துகிறது. எல்லா sessions-ன் structure மற்றும் ranges-ஐயும் பார்த்து இந்த subset தேர்வு செய்தோம். இது exploratory comparison. Independent validation இன்னும் தேவை.

## 5. Run பண்ணுவது

Repo folder-ல் Python 3.9+ மற்றும் curl இருந்தால் முதல் முறை மட்டும் download பண்ணுங்க.

```powershell
py -m src.prepare_data --download
py -m unittest
```

மறுபடியும் run செய்ய `py -m src.prepare_data` போதும். Download பிரச்சனை என்றால் source page-ன் Download All ZIP-ஐ `py -m src.prepare_data --archive path/to/download.zip` என்று கொடுக்கலாம். Script hash verify பண்ணும்.

`data/processed/train.csv` திறந்து cell = PEM2 filter பண்ணிப் பாருங்க. Validation, test CSVs, all_active_steps.csv, audit.csv, summary.json இதே folder-ல் இருக்கும்.

**Phase 2 connection** · Current A-ஐ A/cm² ஆக்க active area தேவை. Area, temperature மற்றும் gas partial pressures இங்கே verify ஆகவில்லை. Phase 2 example defaults-ஐ measured values போல பயன்படுத்தக்கூடாது.

**Review answer** · “I cleaned measured current and voltage readings, kept each session together and used later sessions for evaluation. I still need the cell area to calculate current density.”
