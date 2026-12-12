"""Phase 2. Steady-state, single-cell PEM teaching model. See docs/02-electrochemistry.md."""
from dataclasses import dataclass
from math import asinh, isfinite, log

F = 96485.33212  # C/mol of electrons
R = 8.314462618  # J/(mol K)
T_REF_K = 298.15
DELTA_G_REF = 237130.0  # J/mol H2, liquid water splitting
P_REF_BAR = 1.0


@dataclass(frozen=True)
class Voltage:
    """All components in volts. Overpotentials are positive magnitudes."""
    reversible: float
    anode: float
    cathode: float
    ohmic: float

    @property
    def activation(self) -> float:
        return self.anode + self.cathode

    @property
    def total(self) -> float:
        return self.reversible + self.activation + self.ohmic


def cell_voltage(j: float, *, temperature_c: float = 25.0,
                 h2_bar: float = 1.0, o2_bar: float = 1.0,
                 j0_anode: float = 0.001, j0_cathode: float = 0.1,
                 alpha_anode: float = 0.5, alpha_cathode: float = 0.5,
                 asr: float = 0.15) -> Voltage:
    """Use A/cm² for j and j0, absolute partial pressures in bar, ASR in Ω cm².

    Illustrative parameters, ideal gases and unit liquid water activity.
    Temperature bounds delimit this exercise, not equipment operating limits.
    """
    if not isfinite(j) or j < 0:
        raise ValueError("j must be finite and nonnegative")
    if not 0 <= temperature_c <= 90:
        raise ValueError("Use 0 to 90 degrees Celsius for this example")
    for name, value in (("h2_bar", h2_bar), ("o2_bar", o2_bar),
                        ("j0_anode", j0_anode), ("j0_cathode", j0_cathode),
                        ("asr", asr)):
        if not isfinite(value) or value <= 0:
            raise ValueError(f"{name} must be finite and positive")
    if not (0 < alpha_anode <= 1 and 0 < alpha_cathode <= 1):
        raise ValueError("Transfer coefficients must be in (0, 1]")

    t = temperature_c + 273.15
    rt_f = R * t / F
    # Adapted from Energies 16 (2023) 3379, equations 21–25.
    standard = DELTA_G_REF / (2 * F) - 0.0009 * (t - T_REF_K)
    log_q = log(h2_bar / P_REF_BAR) + 0.5 * log(o2_bar / P_REF_BAR)
    reversible = standard + rt_f / 2 * log_q
    anode = rt_f / alpha_anode * asinh(j / (2 * j0_anode))
    cathode = rt_f / alpha_cathode * asinh(j / (2 * j0_cathode))
    return Voltage(reversible, anode, cathode, j * asr)


if __name__ == "__main__":
    print("Illustrative single cell at 25 °C | gas partial pressures 1 bar each")
    print("j (A/cm²)    Erev (V)    Act (V)    Ohm (V)    Cell (V)")
    for density in (0, 0.1, 0.5, 1, 1.5, 2):
        v = cell_voltage(density)
        print(f"{density:9.2f} {v.reversible:11.5f} {v.activation:10.5f}"
              f" {v.ohmic:10.5f} {v.total:11.5f}")
