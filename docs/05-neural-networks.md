# Phase 5 · Neural network-க்கு physics எப்படி சொல்லிக்கொடுப்பது?

[Training code](../src/neural_models.py) · [Phase 4 equation](04-curve-calibration.md) · [Phase 6 results](06-model-comparison.md)

## 1. Model எதைப் பார்க்கும்?

PEM2-க்கு current கொடுத்தால் cell voltage predict பண்ணணும். Initial முதல் Cycle 5 வரை 6 sweeps × 30 steps = 180 training rows. Input current (A). Target voltage (V). Cycle ID, step number, பழைய voltage எதுவும் network input கிடையாது.

Current, voltage இரண்டுக்கும் training mean-ஐக் கழித்து training standard deviation-ஆல் வகுக்கிறோம். இவற்றை x, y என்று அழைப்போம். Prediction-ஐ மறுபடியும் volts-க்கு மாற்றுகிறோம்.

## 2. Plain NN எப்படி கற்றுக்கொள்ளும்?

ஒரு input, 8 tanh neurons, ஒரு output. ஒவ்வொரு neuron-க்கும் ஒரு weight, ஒரு bias. Output-க்கு 8 weights, ஒரு bias. மொத்தம் 25 trainable parameters.

$$\hat y = c + \sum_{k=1}^{8} v_k\tanh(w_kx+b_k)$$

Actual y-க்கும் prediction-க்கும் உள்ள difference-ஐ square பண்ணி average எடுக்கிறோம். இந்த data loss குறையும்படி weights-ஐ update பண்ணுகிறோம்.

## 3. PINN-க்கு என்ன கூடுதல் தகவல்?

Phase 4 curve எவ்வளவு வேகமாக மாறுது என்பதைக் கணக்கிடலாம்.

$$V = a + b\ln(I/1\,\mathrm A) + rI, \qquad \frac{dV}{dI}=\frac{b}{I}+r$$

1 A-ல் slope சுமார் 0.14645 V/A. அங்கிருந்து current 0.01 A அதிகரித்தால் voltage சுமார் 1.46 mV உயரும் என்று curve சொல்கிறது. இது local approximation.

Training current range-ல் 64 equally spaced points தேர்வு பண்றோம். அங்கே extra measured voltage தேவையில்லை. Network slope-க்கும் equation slope-க்கும் இடையே உள்ள difference-ஐ penalty-ஆ சேர்க்கிறோம். Units சரியாக இருக்க voltage slope-ஐ current standard deviation / voltage standard deviation கொண்டு scale பண்றோம்.

$$L=\operatorname{MSE}(\hat y,y)+\lambda\operatorname{MSE}\left(\frac{d\hat y}{dx},\frac{\sigma_I}{\sigma_V}(b/I+r)\right)$$

Plain NN-க்கு λ = 0. PINN-க்கு λ = 0.1. இதுதான் ஒரே training difference. இது Phase 4-ன் fitted equation அடிப்படையிலான simplified PINN. Phase 2-ன் முழு electrochemistry equations இங்கே enforce பண்ணவில்லை. Slope மட்டும் சரியாக இருந்தாலும் curve முழுவதும் மேலே அல்லது கீழே இருக்கலாம்.

## 4. Run and check

Phase 3 CSVs மற்றும் NumPy இருந்தால் repo root-ல் `py -m src.neural_models` run பண்ணுங்க. ஒவ்வொரு model-க்கும் seeds 0, 1, 2 வைத்து மூன்று முறை train பண்ணி predictions-ஐ average செய்கிறோம். Full-batch Adam, learning rate 0.01, 2,500 updates per run. Training முடிந்த பிறகு weights, scaling மற்றும் curve coefficients `data/processed/pem2_models.npz`-ல் இருக்கும்.

| Cycle 6 validation · 30 readings | MAE (mV) | RMSE (mV) |
|---|---:|---:|
| Phase 4 curve | 21.119 | 22.240 |
| Plain NN | 21.116 | 22.119 |
| PINN | 21.108 | 22.046 |

Validation-ல் difference ரொம்பச் சிறியது. Settings-ஐ அப்படியே வைத்து அடுத்த இரண்டு cycles-ல் compare பண்றோம்.

**Review answer** · “I trained two small networks on the same current and voltage measurements. For the second one, I also penalized differences between the network slope and the slope of our calibrated voltage curve.”
