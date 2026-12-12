"""Run with python -m streamlit run app.py from the repository root."""
import csv
import json
from pathlib import Path

import altair as alt
import numpy as np
import streamlit as st

from src.neural_models import predict

ROOT = Path(__file__).resolve().parent
LABELS = {"curve": "Physics curve", "NN": "Neural network", "PINN": "Physics-informed NN"}
COLORS = ["#116f67", "#4264b7", "#b54d12"]
INK = "#132e42"


def load_demo():
    weights = json.loads((ROOT / "models" / "pem2_weights.json").read_text(encoding="utf8"))
    with (ROOT / "data" / "pem2_results.csv").open(encoding="utf8", newline="") as stream:
        records = list(csv.DictReader(stream))
    return {k: np.array(v) for k, v in weights.items()}, records


def plot(models, amps, measured, sweep, relative):
    # Include the selected current exactly, even between grid points.
    grid = np.unique(np.r_[np.linspace(0.1, 3, 121), amps])
    predictions = predict(models, grid)
    axis = "Difference from physics curve (mV)" if relative else "Cell voltage (V)"
    rows = []
    for key, label in LABELS.items():
        y = predictions[key]
        if relative:
            y = (y - predictions["curve"]) * 1000
        rows.extend(dict(amps=float(i), value=float(v), model=label) for i, v in zip(grid, y))
    x = alt.X("amps:Q", title="Current (A)", scale=alt.Scale(domain=[0.08, 3.02], nice=False),
              axis=alt.Axis(tickCount=7))
    y = alt.Y("value:Q", title=axis, scale=alt.Scale(zero=False))
    base = alt.Chart(alt.Data(values=rows)).encode(
        x=x, y=y, color=alt.Color("model:N", legend=None,
                                 scale=alt.Scale(domain=list(LABELS.values()), range=COLORS)))
    lines = base.mark_line(strokeWidth=2.6).encode(
        strokeDash=alt.StrokeDash("model:N", legend=None,
                                  scale=alt.Scale(domain=list(LABELS.values()),
                                                  range=[[1, 0], [8, 5], [2, 4]])))
    rule = alt.Chart(alt.Data(values=[{"amps": amps}])).mark_rule(
        strokeDash=[4, 4], color="#7e8e9c").encode(x=x)
    selected = base.transform_filter(alt.datum.amps == amps).mark_circle(size=72)
    chart = lines + rule + selected
    if measured is not None and not relative:
        points = [{"amps": float(r["current_A"]), "value": float(r["actual_V"])} for r in sweep]
        points.append({"amps": amps, "value": measured})
        chart += alt.Chart(alt.Data(values=points)).mark_circle(color=INK, opacity=0.9).encode(
            x=x, y=y, size=alt.condition(alt.datum.amps == amps, alt.value(115), alt.value(21)),
            tooltip=[alt.Tooltip("amps:Q", title="A", format=".5f"),
                     alt.Tooltip("value:Q", title="Measured V", format=".5f")])
    return (chart.properties(height=255).configure_view(stroke=None)
            .configure_axis(gridColor="#dfe7ec", domain=False, tickSize=0, labelPadding=7,
                            titlePadding=10, labelColor="#476175", titleColor=INK))


def main():
    st.set_page_config(page_title="PEM2 · Voltage explorer", page_icon="⚡", layout="wide")
    st.html("""<style>
    .block-container {max-width:1080px;padding:3.7rem 1.5rem 2rem}
    .kicker {font-weight:700;color:#087768;font-size:.78rem;letter-spacing:.13em}
    .block-container h1 {letter-spacing:-.04em;line-height:1.12;padding:0 0 .3rem}
    div[data-testid="stMetric"] {background:white;padding:14px 18px;border-radius:12px;
      border:1px solid #dfe7ec}
    div[data-testid="stMetricValue"] {font-variant-numeric:tabular-nums}
    </style>""")
    models, records = load_demo()
    st.html('<div class="kicker">PEM-PHYSICSML &nbsp; / &nbsp; PEM2</div>')
    st.title("Voltage explorer")
    st.write("At about 1 A, this cell needed 1.688 V at first and 1.754 V by cycle 8. "
             "Can the last reading help predict the next one?")
    with st.expander("See how the voltage changed"):
        with (ROOT / "data" / "sweeps.csv").open(encoding="utf8", newline="") as source:
            sample = [{"cycle": int(r["cycle"]), "voltage": float(r["voltage_V"])}
                      for r in csv.DictReader(source)
                      if r["cell"] == "PEM2" and r["step"] == "21"]
        history = alt.Chart(alt.Data(values=sample)).mark_line(
            color=COLORS[0], point=True, strokeWidth=3).encode(
            x=alt.X("cycle:O", title="PEM2 cycle at about 1 A", axis=alt.Axis(labelAngle=0)),
            y=alt.Y("voltage:Q", title="Measured voltage (V)", scale=alt.Scale(zero=False)),
            tooltip=[alt.Tooltip("cycle:O", title="Cycle"),
                     alt.Tooltip("voltage:Q", title="Voltage (V)", format=".5f")])
        st.altair_chart(history.properties(height=190), use_container_width=True)
        st.write("Across four cells, using the last reading at the same step gave the "
                 "lowest average error, **9.89 mV**. A curve fitted to all earlier readings "
                 "averaged **29.88 mV**. Adding a neural network to the last reading gave **12.22 mV**.")
        st.markdown("We updated the history after each cycle. The original PEM2 demo below keeps "
                   "its models fixed. [Open the Python notebook](https://github.com/Dinesh0401/"
                   "PEM-PhysicsML/blob/main/notebooks/Experiments.ipynb)")
    mode = st.radio("Input mode", ["Recorded reading", "Custom current"],
                    horizontal=True, label_visibility="collapsed")
    sweep = []
    if mode == "Recorded reading":
        left, right = st.columns([1, 2])
        cycle = left.selectbox("Cycle", [7, 8])
        step = right.slider("Sweep step", 1, 30, 21)
        sweep = [r for r in records if int(r["cycle"]) == cycle]
        row = next(r for r in sweep if int(r["step"]) == step)
        amps, measured = float(row["current_A"]), float(row["actual_V"])
        st.markdown(f"Current **{amps:.5f} A**　 ·　 Measured **{measured:.5f} V**")
    else:
        left, right = st.columns(2)
        amps = left.number_input("Current (A)", 0.1, 3.0, 1.0, 0.01, format="%.3f")
        measured = right.number_input("Measured voltage (V) · optional", min_value=0.,
                                      value=None, step=0.001, format="%.5f",
                                      placeholder="Enter a reading to calculate errors")

    predictions = predict(models, [amps])
    for col, (key, label), color in zip(st.columns(3), LABELS.items(), ("green", "blue", "orange")):
        value = predictions[key][0]
        error = None if measured is None else f"{1000*(measured-value):+.2f} mV"
        col.metric(f":{color}[●] {label}",
                   f"{value:.5f} V", delta=error, delta_color="off")
    if measured is not None:
        st.caption("Error = measured − predicted. A positive value means the model predicted too low.")
    else:
        st.caption("Enter a measured voltage above to see signed errors in millivolts.")

    relative = st.toggle("Zoom in on model differences", value=False)
    st.altair_chart(plot(models, amps, measured, sweep, relative), use_container_width=True)
    if relative:
        st.caption("Zero is the physics curve. The other lines show how far each prediction is above or below it.")
    elif measured is not None:
        st.caption("Dark dots show measurements. The dashed vertical line marks the selected current.")
    else:
        st.caption("The three curves overlap closely. Use the zoom switch to see their differences.")
    with st.expander("How to read these results"):
        st.write("All three models use current alone. The physics-informed network also learned "
                 "the slope of the simplified physics curve during training.")
        st.write("On the 60 readings from Cycles 7 and 8, the three models averaged about "
                 "41 mV absolute error. Copying the same step from Cycle 6 averaged 19.95 mV "
                 "when that earlier measurement was available.")
        st.download_button("Download 60 test readings and predictions",
                           (ROOT / "data" / "pem2_results.csv").read_bytes(), "pem2_results.csv", "text/csv")
    st.caption("PEM2 research demo · [Nguyen et al., Mendeley Data V2](https://doi.org/10.17632/93jz2rgy4d.2) "
               "· [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · Selected steps with model predictions")


if __name__ == "__main__":
    main()
