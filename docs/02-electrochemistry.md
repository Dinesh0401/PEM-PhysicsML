# Phase 2 · ஒரு PEM cell-க்கு ஏன் கூடுதல் voltage தேவை?

[Phase 1](01-voltage-basics.md) · [Python model](../src/electrochemistry.py) · [Tests](../tests/test_electrochemistry.py)

ஒரே cell-ல் 50 A current கொடுக்கிறோம். Active area 50 cm². Temperature 25 °C. Hydrogen, oxygen இரண்டுக்கும் அவற்றின் பக்கத்தில் partial pressure தலா 1 bar absolute. இந்த நிலையில் voltage எவ்வளவு இருக்கும் என்பதை கையால் கணக்கிட்டு code-ல் சரிபார்ப்போம். எல்லா example parameters-ம் பயிற்சிக்காகத் தேர்ந்தெடுத்தவை.

## 1. Current-ஐ ஏன் area-வால் வகுக்கிறோம்?

50 A என்பது ஒரு வினாடியில் போகும் மொத்த charge 50 C என்பதைக் குறிக்குது. அந்த current எவ்வளவு பரப்பில் பரவுது என்பதும் electrode reaction-க்கு முக்கியம்.

$$j=I/A=50/50=1\ \mathrm{A/cm^2}$$

Python-ல் `cell_voltage(1)` என்று கொடுக்கணும். `cell_voltage(50)` கொடுத்தால் 50 A/cm² என்று எடுத்துக்கொள்ளும்.

## 2. Thermodynamics முதல் voltage வரை

ஒரு mole hydrogen-க்கான reaction இதுதான்.

$$\mathrm{H_2O(l)\rightarrow H_2(g)+\tfrac12 O_2(g)}$$

Constant temperature மற்றும் pressure-ல் reversible process-க்கு தேவையான minimum electrical work-ஐ Gibbs free energy change கொடுக்கும். ΔH என்பது enthalpy change. TΔS என்பது reversible heat contribution.

$$\Delta G=\Delta H-T\Delta S$$

25 °C standard state-ல் liquid water splitting-க்கு ΔG° சுமார் 237.13 kJ/mol H₂. அதாவது 237130 J/mol. Hydrogen உருவாகும் cathode reaction-ஐப் பாருங்க.

$$2H^+ + 2e^- \rightarrow H_2$$

ஒரு mole H₂-க்கு இரண்டு mole electrons தேவை. ஒரு mole electrons-ன் charge magnitude F ≈ 96485 C/mol. அதனால்தான் denominator-ல் 2F வருது. J/C என்பதுதான் volt.

$$E^\circ_{25}=\frac{237130}{2\times96485.33212}\approx1.22884\ \mathrm V$$

இது equilibrium reference. இந்த voltage-ல் 50 A கிடைக்கும் என்று அர்த்தம் கிடையாது. Zero current-ல் நம்ம ideal model இந்த மதிப்புக்குத் திரும்பும். Phase 1 linear equation-ஐ zero current-க்கு extrapolate பண்ணவில்லை.

## 3. Temperature, pressure மாறினால் என்ன நடக்கும்?

Temperature-ஐ முதலில் Kelvin-க்கு மாற்றுறோம். 25 °C = 298.15 K. Standard potential-க்கு ஒரு local linear approximation பயன்படுத்துறோம்.

$$E^\circ(T)\approx E^\circ_{25}-0.0009(T-298.15)$$

Nernst equation-க்காக gas partial pressures-ஐ standard pressure 1 bar-ஆல் வகுக்கிறோம். இந்த ratios-ஐ h, o என்று வைத்துக்கொள்வோம். Ideal gases, liquid water activity 1 எனக் கொள்கிறோம்.

$$E_{rev}=E^\circ(T)+\frac{RT}{2F}\left(\ln h+\frac12\ln o\right)$$

R ≈ 8.31446 J/(mol K). Oxygen-க்கு ஏன் பாதி? Step 2 reaction-ல் O₂ coefficient ½. இரண்டு ratios-ம் 1 என்றால் ln(1) = 0. அதனால் நம்ம example-ல் pressure correction zero. Python `log` natural logarithm தரும்.

**சின்ன experiment** · 25 °C-ல் H₂ partial pressure மட்டும் 2 bar ஆக்கினால் correction ≈ +8.90 mV. O₂ மட்டும் 4 bar ஆக்கினாலும் இதே விடை. Gauge pressure அல்லது total stack pressure-ஐ நேரடியாக இங்கே பயன்படுத்தக்கூடாது.

## 4. Reaction speed-க்கு என்ன செலவு?

Electrode surface-ல் reaction வேகமாக நடக்க கூடுதல் voltage தேவை. Anode, cathode இரண்டுக்கும் தனித்தனியாக activation overpotential magnitude கணக்கிடுகிறோம். கீழே உள்ள convention [Energies, Eq. 24](https://www.mdpi.com/1996-1073/16/8/3379) அடிப்படையில் உள்ளது.

$$\eta_k=\frac{RT}{\alpha_k F}\operatorname{asinh}\left(\frac{j}{2j_{0,k}}\right)$$

j₀ என்பது exchange current density. ஒரே j, α, T வைத்தால் அதிக j₀ உள்ள electrode-க்கு குறைந்த activation voltage போதும். α என்பது dimensionless transfer coefficient. asinh என்பது inverse hyperbolic sine. Calculator-ல் இல்லையென்றால் கீழே உள்ள identity பயன்படுத்தலாம்.

$$\operatorname{asinh}(x)=\ln(x+\sqrt{x^2+1})$$

| Electrode | j₀ (A/cm²) | α | j/(2j₀) | η (V) |
|---|---:|---:|---:|---:|
| Anode | 0.001 | 0.5 | 500 | 0.35496 |
| Cathode | 0.1 | 0.5 | 5 | 0.11883 |

Full precision-ல் கூட்டினால் activation ≈ 0.47378 V. இந்த example-ல் anode contribution அதிகம். வேறு cell-க்கு parameters மாறலாம்.

## 5. Resistance ஏன் straight line?

Ohm's law படி voltage drop = current × resistance. ASR என்பது resistance × active area. அதனால் current density-யோடு ASR-ஐப் பெருக்கலாம்.

$$\eta_{ohm}=IR_{cell}=(I/A)(R_{cell}A)=j\,ASR$$

ASR = 0.15 Ω·cm² எனக் கொள்வோம். 1 A/cm² × 0.15 Ω·cm² = 0.15 V. ASR மாறாமல் இருந்தால் j இரட்டிப்பானதும் இந்த loss இரட்டிப்பாகும்.

## 6. எல்லாத்தையும் சேர்த்தால்

$$V_{cell}=E_{rev}+\eta_{an}+\eta_{ca}+\eta_{ohm}$$

**1.22884 + 0.47378 + 0.15000 = 1.85262 V.** Phase 1 estimate 1.70 V. இரண்டுக்கும் இடையே 152.62 mV வித்தியாசம். இது இரண்டு estimates-ன் difference. Prediction error கணக்கிட அதே conditions-ல் எடுத்த measurement தேவை.

![Current density versus cell voltage and its components](figures/polarization.svg)

Graph-ல் x = 1 என்ற இடத்தில் மேலே போங்க. Purple line மாறவில்லை, ஏனெனில் temperature, pressure மாறவில்லை. Orange curve முதலில் வேகமாக உயர்ந்து பிறகு மெதுவாக உயர்கிறது. Green line-ன் slope ASR. மூன்றின் கூட்டுத்தொகை blue line. இதுதான் இந்த model-ன் polarization curve.

## 7. Python-ல் நீங்களே சரிபார்க்கலாம்

Repository root-ல் Windows terminal திறந்து இந்த commands run பண்ணுங்க.

```powershell
py -m src.electrochemistry
py -m unittest -v
py -c "from src.electrochemistry import cell_voltage as v; print(v(1)); print(v(1).total)"
py -c "from src.electrochemistry import cell_voltage as v; print(1000*(v(1,h2_bar=2).total-v(1).total))"
```

1. `cell_voltage` input units-க்கான basic checks பண்ணும். Numeric input மட்டும் வைத்து units சரிதானா என்று கண்டுபிடிக்க முடியாது.
2. `standard`, `log_q`, `reversible` Step 2–3 கணக்குகளைச் செய்கின்றன.
3. `anode`, `cathode` இரண்டு asinh terms. `j * asr` resistance drop.
4. `Voltage` object components-ஐ தனித்தனியாக வைத்திருக்கும். `.activation` மற்றும் `.total` calculated properties.
5. Tests-ல் hand calculation, zero-current limit, temperature, gas pressure ratios, current response, ASR மற்றும் invalid inputs verify ஆகும்.

**Practice** · j = 1.5 A/cm². ASR மட்டும் 0.15-லிருந்து 0.25 Ω·cm² ஆக மாறினால் total voltage எவ்வளவு உயரும்?

<details><summary>விடையைப் பார்க்க</summary>

1.5 × (0.25 − 0.15) = 0.15 V increase. 1.96901 V → 2.11901 V. மற்ற parameters மாறவில்லை என்பதுதான் முக்கியம்.

</details>

## 8. Review-ல் எப்படி explain பண்ணலாம்?

> I split the voltage of one PEM cell into a reversible term and two losses. At one ampere per square centimetre, my example gives 1.229 volts for the reversible term, 0.474 volts for activation and 0.150 volts for resistance. I tested each term separately. The next step is to compare the model with experimental measurements.

**Why build this before ML?** பின்னால் ஒரே held-out measurements-ல் calibrated physics, neural network, hybrid model மூன்றையும் compare பண்ண ஒரு reference கிடைக்கும்.

**What is missing?** Steady-state single-cell approximation மட்டுமே. j₀, α, ASR இப்போ fixed. Temperature மாறினால் இவையும் மாறலாம். Water transport, bubbles, mass-transfer losses, startup, aging போன்றவை சேர்க்கவில்லை. 0–90 °C என்பது இந்த exercise-க்கு வைத்த input range. Equipment limits அல்லது validated accuracy range என்று கருதக்கூடாது. Fault detection, parameter fitting, ML training இன்னும் செய்யவில்லை.

**Phase 3 checklist** · Data source, license, timestamp, current, active area, temperature, gas pressure definitions, cell vs stack voltage, units சரிபார்க்கணும். Split by time before fitting. Test readings-ஐ untouched-ஆ வைக்கணும்.

## References and adaptations

- [Technical University of Munich, section 2 on PEM water electrolysis](https://mediatum.ub.tum.de/doc/1463630/document.pdf#page=24) covers Gibbs energy and Faraday's constant.
- [Energies 16 (2023), 3379, section 3.1.4, equations 21–25](https://doi.org/10.3390/en16083379) gives the voltage decomposition, Nernst correction and electrode terms. We anchor the linear temperature approximation at 298.15 K using rounded standard Gibbs energy and use a lumped ASR. The illustrative electrode parameters are not fitted results from that paper.
