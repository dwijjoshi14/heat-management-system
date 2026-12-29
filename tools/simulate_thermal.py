#!/usr/bin/env python3
"""Closed-loop thermal simulation and circuit schematic.

The controller in the loop is the exact logic from
arduino/heat_management_system.ino: TMP36 conversion through the Uno
10-bit ADC, the 30/60/85 C threshold bands, fan values 0/120/180/255
and the inverted PWM duty on D6 that drives the PMOS high-side switch.
Thresholds and fan values are parsed out of the sketch so the
simulation cannot drift from the firmware.

The plant is a first-order thermal model of the cooled enclosure:

    C dT/dt = P_heat - (k_passive + k_fan * duty) (T - T_ambient)

with the simulation parameters stated below. A heat load step is
applied, the enclosure warms through the bands, and the fan holds it
in the high band. The sensor reading includes ADC quantization, which
is why the measured trace steps in 0.49 C counts.

Outputs:
  docs/thermal_simulation.png   temperature, fan duty, LED band
  docs/simulation_results.json  parameters and measured results
  docs/circuit.png              schematic from the sketch pin map

    pip install matplotlib numpy
    python3 tools/simulate_thermal.py
"""
import json
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
SKETCH = (ROOT / "arduino/heat_management_system.ino").read_text()

# Plant and run parameters, stated so the run reproduces exactly.
T_AMBIENT_C = 25.0
HEAT_LOAD_W = 16.0        # enclosure heat load after the step
HEAT_STEP_S = 20.0        # load turns on here
THERMAL_CAPACITY_J_PER_K = 140.0
K_PASSIVE_W_PER_K = 0.16  # natural convection, fan off
K_FAN_W_PER_K = 0.30      # added conductance at full fan duty
LOOP_S = 0.2              # sketch delay(200)
DURATION_S = 900.0


def bands():
    """(threshold, fanSpeed) pairs parsed from the sketch, highest first."""
    pairs = re.findall(r"tempC > ([0-9.]+)\) \{\s*\n\s*fanSpeed = ([0-9]+);",
                       SKETCH)
    if len(pairs) != 3:
        raise SystemExit(f"expected 3 threshold bands in the sketch, {pairs}")
    return [(float(t), int(f)) for t, f in pairs]


def fan_speed_for(temp_c, pairs):
    for threshold, speed in pairs:
        if temp_c > threshold:
            return speed
    return 0


def tmp36_reading(temp_c):
    """Sketch conversion: TMP36 volts, 10-bit ADC, back to degrees."""
    volts = 0.5 + temp_c / 100.0
    raw = round(volts / 5.0 * 1023)
    raw = max(0, min(1023, raw))
    return (raw * (5.0 / 1023.0) - 0.5) * 100.0


def run_simulation():
    pairs = bands()
    steps = int(DURATION_S / LOOP_S)
    times, temps, readings, duties, gate_duties = [], [], [], [], []
    temp = T_AMBIENT_C
    band_time = {0: 0.0, 120: 0.0, 180: 0.0, 255: 0.0}
    for k in range(steps + 1):
        t = k * LOOP_S
        reading = tmp36_reading(temp)
        speed = fan_speed_for(reading, pairs)
        duty = speed / 255.0
        times.append(t)
        temps.append(temp)
        readings.append(reading)
        duties.append(duty * 100)
        gate_duties.append((255 - speed) / 255.0 * 100)
        band_time[speed] = band_time.get(speed, 0.0) + LOOP_S
        heat = HEAT_LOAD_W if t >= HEAT_STEP_S else 0.0
        conductance = K_PASSIVE_W_PER_K + K_FAN_W_PER_K * duty
        # Exact step for the linear plant over one loop period.
        t_ss = T_AMBIENT_C + heat / conductance
        temp = t_ss + (temp - t_ss) * np.exp(
            -conductance * LOOP_S / THERMAL_CAPACITY_J_PER_K)

    temps = np.array(temps)
    settled = temps[int((DURATION_S - 100) / LOOP_S):]
    results = {
        "method": "closed-loop simulation: exact sketch threshold logic and "
                  "TMP36/ADC conversion around a first-order thermal plant",
        "parameters": {
            "ambient_c": T_AMBIENT_C, "heat_load_w": HEAT_LOAD_W,
            "heat_step_s": HEAT_STEP_S,
            "thermal_capacity_j_per_k": THERMAL_CAPACITY_J_PER_K,
            "k_passive_w_per_k": K_PASSIVE_W_PER_K,
            "k_fan_w_per_k_at_full_duty": K_FAN_W_PER_K,
            "loop_s": LOOP_S, "duration_s": DURATION_S,
            "threshold_bands_c_to_fan_pwm": [[t, f] for t, f in pairs],
        },
        "peak_temperature_c": round(float(temps.max()), 2),
        "settled_temperature_c_mean_last_100s": round(float(settled.mean()), 2),
        "settled_temperature_c_min_last_100s": round(float(settled.min()), 2),
        "settled_temperature_c_max_last_100s": round(float(settled.max()), 2),
        "time_in_band_s": {str(k): round(v, 1) for k, v in band_time.items()},
    }
    return times, temps, readings, duties, gate_duties, pairs, results


def simulation_figure(data):
    times, temps, readings, duties, gate_duties, pairs, results = data
    fig, (ax, ax2) = plt.subplots(2, 1, sharex=True, figsize=(9.5, 6))
    ax.plot(times, temps, color="#c55a11", lw=1.8, label="enclosure temperature")
    ax.plot(times, readings, color="0.55", lw=0.8,
            label="TMP36 reading through the 10-bit ADC")
    for threshold, _ in pairs:
        ax.axhline(threshold, color="0.75", lw=0.8, ls="--")
        ax.text(DURATION_S, threshold + 1, f"{threshold:g} C band",
                ha="right", fontsize=8, color="0.4")
    ax.axvline(HEAT_STEP_S, color="0.75", lw=0.8, ls=":")
    ax.text(HEAT_STEP_S + 6, 32, f"{HEAT_LOAD_W:g} W heat load on",
            fontsize=8, color="0.4")
    ax.set_ylabel("temperature (C)")
    ax.set_title(
        "Closed-loop thermal simulation with the sketch threshold logic\n"
        f"holds the high band at {results['settled_temperature_c_mean_last_100s']} C mean "
        f"over the last 100 s, peak {results['peak_temperature_c']} C",
        fontsize=10, loc="left")
    ax.grid(alpha=0.25)
    ax.legend(frameon=False, fontsize=8)
    ax2.step(times, duties, where="post", color="#1f4e79", lw=1.6,
             label="fan duty")
    ax2.step(times, gate_duties, where="post", color="#c55a11", lw=1.2,
             ls="--", label="D6 duty to PMOS gate (inverted)")
    ax2.set_ylabel("duty (percent)")
    ax2.set_xlabel("time (s)")
    ax2.grid(alpha=0.25)
    ax2.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    out = ROOT / "docs/thermal_simulation.png"
    fig.savefig(out, dpi=180)
    print(f"wrote {out}")


def circuit_figure():
    """Schematic-style drawing from the sketch pin map."""
    fig, ax = plt.subplots(figsize=(10, 5.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.6)
    ax.axis("off")

    def part(x, y, w, h, title, fc="#eef3f8"):
        ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec="#1f4e79", lw=1.4))
        ax.text(x + w / 2, y + h - 0.26, title, ha="center", fontsize=9.5,
                fontweight="bold")

    def pin_left(x, y, label):
        ax.plot([x - 0.35, x], [y, y], color="0.25", lw=1.2)
        ax.text(x + 0.08, y, label, va="center", fontsize=8.5)

    def pin_right(x, y, label):
        ax.plot([x, x + 0.35], [y, y], color="0.25", lw=1.2)
        ax.text(x - 0.08, y, label, va="center", ha="right", fontsize=8.5)

    def net(x1, y1, x2, y2, label=""):
        ax.plot([x1, x2], [y1, y2], color="0.25", lw=1.2)
        if label:
            ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 0.13, label,
                    ha="center", fontsize=8.5)

    part(0.6, 3.4, 1.9, 1.8, "TMP36")
    pin_left(0.6, 4.75, "VCC 5V")
    pin_left(0.6, 4.25, "GND")
    pin_right(2.5, 4.5, "OUT")

    part(4.0, 1.6, 2.3, 3.6, "Arduino Uno")
    pin_left(4.0, 4.5, "A0")
    pin_left(4.0, 3.9, "5V, GND")
    for y, label in ((4.7, "D6 PWM"), (4.05, "D9"), (3.4, "D12 to RS"),
                     (2.95, "D11 to E"), (2.5, "D5 to LCD D4"), (2.05, "D4 to LCD D5"),
                     (1.85, "D3/D2 to LCD D6/D7")):
        pin_right(6.3, y, label)
    net(2.85, 4.5, 3.65, 4.5, "analog in")

    # PMOS high-side switch and fan.
    part(8.0, 4.15, 1.8, 1.05, "PMOS switch", fc="#fdf1e7")
    pin_left(8.0, 4.7, "gate")
    pin_left(8.0, 4.32, "source: fan supply")
    net(6.65, 4.7, 7.65, 4.7, "inverted PWM")
    part(8.0, 2.95, 1.8, 0.95, "DC fan", fc="#fdf1e7")
    pin_left(8.0, 3.4, "drain to fan +")
    ax.plot([8.9, 8.9], [4.15, 3.9], color="0.25", lw=1.2)

    part(8.0, 1.75, 1.8, 0.95, "80 LED NeoPixel", fc="#eaf5ea")
    pin_left(8.0, 2.25, "DIN")
    net(6.65, 4.05, 7.4, 4.05)
    ax.plot([7.4, 7.4], [4.05, 2.25], color="0.25", lw=1.2)
    net(7.4, 2.25, 7.65, 2.25, "D9 data")

    part(8.0, 0.65, 1.8, 0.85, "16x2 LCD", fc="#f3eef8")
    pin_left(8.0, 1.05, "RS E D4-D7")
    ax.text(7.15, 1.35, "4-bit bus", ha="center", fontsize=8.5, color="0.3")

    ax.text(5, 0.45,
            "Gate low turns the PMOS on, so the sketch writes 255 minus the "
            "fan value on D6.\nFan supply and transistor part are chosen at "
            "build time for the fan in hand.",
            ha="center", fontsize=9, color="0.25")
    ax.set_title("Heat management circuit schematic, pins as coded in the "
                 "sketch", fontsize=11, loc="left")
    fig.tight_layout()
    out = ROOT / "docs/circuit.png"
    fig.savefig(out, dpi=180)
    print(f"wrote {out}")


def main():
    data = run_simulation()
    simulation_figure(data)
    circuit_figure()
    out = ROOT / "docs/simulation_results.json"
    out.write_text(json.dumps(data[-1], indent=2) + "\n")
    print(f"wrote {out}")
    print(json.dumps(data[-1], indent=2))


if __name__ == "__main__":
    main()
