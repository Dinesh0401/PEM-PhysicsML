# PEM-PhysicsML · Tamil learning notes

[Live demo](https://pem-physicsml.streamlit.app/) · [Experiments Notebook](../notebooks/Experiments.ipynb) · [Screenshots](screenshots/) · [Project overview](../README.md)

Demo காட்ட முதலில் [Voltage explorer](07-streamlit-demo.md) திறங்க. ஒவ்வொரு கட்டத்தையும் புரிந்துகொள்ள கீழே உள்ள வரிசையில் படிக்கலாம். எல்லா commands-ஐயும் project root-ல் run பண்ணுங்க.

| Step | Notes | Python |
|---|---|---|
| 01 | [Current, voltage and prediction error](01-voltage-basics.md) | [Linear example](../src/linear_baseline.py) |
| 02 | [Electrochemical voltage components](02-electrochemistry.md) | [Electrochemistry](../src/electrochemistry.py) |
| 03 | [Preparing experimental readings](03-data-preparation.md) | [Prepare data](../src/prepare_data.py) |
| 04 | [Fitting a voltage curve](04-curve-calibration.md) | [Calibrate curve](../src/calibrate_curve.py) |
| 05 | [Neural network and physics loss](05-neural-networks.md) | [Neural models](../src/neural_models.py) |
| 06 | [Comparing model errors](06-model-comparison.md) | [Evaluate models](../src/evaluate_models.py) |
| 07 | [Streamlit dashboard and Windows setup](07-streamlit-demo.md) | [Application](../app.py) |
| 08–10 | [Previous readings, corrections and four-cell evaluation](../notebooks/Experiments.ipynb) | [Run in Colab](https://colab.research.google.com/github/Dinesh0401/PEM-PhysicsML/blob/main/notebooks/Experiments.ipynb) |
