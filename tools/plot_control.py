#!/usr/bin/env python3
"""Plot the control law that is actually in the sketch, and draw the circuit.

The sketch is threshold control, not PID (PID is listed under "What I'd
Improve Next" in the README), so the left panel is the real transfer curve:
fan percent against temperature, with the inverted PWM duty that goes to the
PMOS gate on D6. The right panel is the TMP36 conversion the sketch uses,
voltage = 0.5 + temp/100, read through the Uno's 10-bit ADC, which is why
one ADC count is about 0.49 C. Thresholds and fan values are parsed out of
arduino/heat_management_system.ino.

docs/circuit.png is a schematic of the described design: TMP36 into A0,
D6 driving the PMOS high-side switch, LCD and NeoPixel strip on their coded
pins. The Wokwi diagram has no fan or PMOS part (the PWM is shown on a logic
analyzer instead), and no fan supply voltage or transistor part number is
recorded in the repo, so neither is invented here.

    pip install matplotlib
    python3 tools/plot_control.py
"""
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parent.parent
SKETCH = (ROOT / "arduino/heat_management_system.ino").read_text()


def bands():
    """(threshold, fanSpeed) pairs in sketch order, highest first."""
    pairs = re.findall(r"tempC > ([0-9.]+)\) \{\s*\n\s*fanSpeed = ([0-9]+);", SKETCH)
    if len(pairs) != 3:
        raise SystemExit(f"expected 3 threshold bands in the sketch, found {pairs}")
    return [(float(t), int(f)) for t, f in pairs]


def control_figure():
    pairs = bands()  # [(85, 255), (60, 180), (30, 120)], else 0
    temps = [x / 10 for x in range(0, 1101)]

    def fan_speed(temp):
        for threshold, speed in pairs:
            if temp > threshold:
                return speed
        return 0

    fan_pct = [fan_speed(t) * 100 / 255 for t in temps]
    gate_pct = [(255 - fan_speed(t)) * 100 / 255 for t in temps]
    # TMP36 as coded: tempC = (raw * 5/1023 - 0.5) * 100, so the sensor
    # voltage for a true temperature is 0.5 + temp/100 and one ADC count
    # (5/1023 V) is 0.489 C.
    volts = [0.5 + t / 100 for t in temps]
    counts = [round(v / 5 * 1023) for v in volts]
    readback = [(c * 5 / 1023 - 0.5) * 100 for c in counts]

    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(9.5, 4.2))
    ax.step(temps, fan_pct, where="post", color="#c55a11", lw=1.8, label="fan speed")
    ax.step(temps, gate_pct, where="post", color="#1f4e79", lw=1.4, ls="--",
            label="D6 duty to PMOS gate (inverted)")
    for threshold, _ in pairs:
        ax.axvline(threshold, color="0.7", lw=0.8)
    ax.set_xlabel("temperature (C)")
    ax.set_ylabel("percent")
    ax.set_title("Threshold control in the sketch\n(not PID)", fontsize=10, loc="left")
    ax.grid(alpha=0.25)
    ax.legend(frameon=False, fontsize=8)

    error = [rb - t for rb, t in zip(readback, temps)]
    ax2.plot(temps, error, color="#c55a11", lw=1.0)
    ax2.axhline(0, color="0.6", lw=0.8)
    ax2.set_xlabel("temperature (C)")
    ax2.set_ylabel("read back error (C)")
    ax2.set_title("TMP36 into A0: 10-bit ADC quantization\n"
                  "(0.5 + temp/100 V, one count is 0.49 C)", fontsize=10, loc="left")
    ax2.grid(alpha=0.25)
    fig.tight_layout()
    out = ROOT / "docs/control_curve.png"
    fig.savefig(out, dpi=180)
    print(f"wrote {out}; bands {pairs}, fan at 70 C = {fan_speed(70) * 100 // 255}%")


def circuit_figure():
    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.2)
    ax.axis("off")

    def box(x, y, w, h, text, fc="#eef3f8"):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.06",
                                    fc=fc, ec="#1f4e79"))
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=9)

    def wire(x1, y1, x2, y2, text=""):
        ax.plot([x1, x2], [y1, y2], color="0.3", lw=1.2)
        if text:
            ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 0.15, text, ha="center", fontsize=8.5)

    box(0.3, 3.3, 1.9, 1.0, "TMP36\nVCC 5V, GND")
    box(4.0, 1.6, 2.1, 2.6, "Arduino Uno\nthreshold logic\n200 ms loop")
    box(7.9, 3.7, 1.8, 0.9, "PMOS high-side\nswitch")
    box(7.9, 2.45, 1.8, 0.9, "DC fan")
    box(7.9, 1.2, 1.8, 0.9, "16x2 LCD")
    box(0.3, 0.7, 1.9, 0.9, "80 LED NeoPixel\nstrip")
    wire(2.2, 3.8, 4.0, 3.8, "OUT to A0")
    wire(6.1, 3.9, 7.9, 4.15, "D6, inverted PWM")
    wire(8.8, 3.7, 8.8, 3.35)
    ax.text(8.65, 3.52, "to fan; supply not recorded", fontsize=8, ha="right", va="center", color="0.3")
    wire(6.1, 2.2, 7.9, 1.75)
    ax.text(7.0, 2.25, "RS 12, E 11,\nD4-D7 = 5,4,3,2", ha="center", fontsize=8.5)
    wire(4.0, 1.9, 2.2, 1.35, "DIN on D9")
    ax.text(5, 0.35, "Schematic of the design as coded and described. The Wokwi build "
                     "shows D6 on a logic analyzer\nbecause it has no fan or PMOS part; "
                     "no transistor part number or fan supply is recorded in the repo.",
            ha="center", fontsize=8.5, color="0.3")
    ax.set_title("Heat management circuit, pins from arduino/heat_management_system.ino",
                 fontsize=11, loc="left")
    fig.tight_layout()
    out = ROOT / "docs/circuit.png"
    fig.savefig(out, dpi=180)
    print(f"wrote {out}")


def main() -> int:
    control_figure()  # circuit.png comes from tools/simulate_thermal.py
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
