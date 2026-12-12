"""Illustrative linear approximation at fixed conditions, with synthetic constants."""
from math import isfinite

INTERCEPT_V = 1.50
SLOPE_OHM_CM2 = 0.20


def predict_voltage(current_density_a_cm2: float) -> float:
    """Estimate cell voltage in the illustrative positive-current regime."""
    if not isfinite(current_density_a_cm2) or current_density_a_cm2 <= 0:
        raise ValueError("Expected a finite positive current density in A/cm²")
    return INTERCEPT_V + SLOPE_OHM_CM2 * current_density_a_cm2


def residual(measured_v: float, predicted_v: float) -> float:
    """Positive means the measured voltage exceeds the estimate."""
    if not all(isfinite(v) for v in (measured_v, predicted_v)):
        raise ValueError("Expected finite voltages")
    return measured_v - predicted_v


if __name__ == "__main__":
    print("Synthetic example | j (A/cm²) | measured (V) | predicted (V) | residual (mV)")
    for j, measured in [(0.5, 1.59), (1.0, 1.74), (1.5, 1.80)]:
        estimate = predict_voltage(j)
        print(f"{'':17} | {j:9.2f} | {measured:12.2f} | {estimate:13.2f} | "
              f"{1000 * residual(measured, estimate):+13.1f}")
