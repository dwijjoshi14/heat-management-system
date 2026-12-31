# Heat Management System

A temperature-controlled cooling system on an Arduino Uno. It reads a
TMP36 sensor, drives a DC fan through a PMOS high-side switch with PWM,
shows temperature and fan speed on a 16x2 LCD, and colours an 80-LED
NeoPixel strip by thermal band. The control law is threshold switching
at 30, 60 and 85 C, modelled and simulated below and runnable in Wokwi
and Tinkercad.

> **Group Project** — MTE301 (Programming for Mechatronics), Toronto Metropolitan
> University, Fall 2025.  
> Team: Dwij Joshi · Abed Alabbar · Mueez Ahmad Nauman · Melika Olfatian

## Live demo: run it in Wokwi

[![Run in Wokwi](https://img.shields.io/badge/Wokwi-Run%20the%20circuit-0091DD?style=flat-square)](https://wokwi.com/projects/484356379622019073)

**Run it in Wokwi:** https://wokwi.com/projects/484356379622019073

This is a Wokwi circuit you can press play on. It runs the same sketch as `arduino/heat_management_system.ino` on an Arduino Uno with a TMP36 on A0, the 16x2 LCD, the 80 pixel NeoPixel strip and the fan PWM on D6.

[![Heat Management System running in Wokwi at 70 C](wokwi/simulation.png)](https://wokwi.com/projects/484356379622019073)

- **In the circuit:** the Arduino sketch, the TMP36 transfer function, the LCD, the NeoPixel strip and the PWM duty on D6, all running in the Wokwi simulator.
- **Fan output:** Wokwi has no DC fan part, so the fan drive is shown on the logic analyzer and through the LCD percent readout. The PMOS switch and fan are in the schematic below.
- **How to run:** open the Wokwi link and press the green Start button. Click the TMP36 breakout and move the temperature slider; open the Logic Analyzer to watch the PWM on D6. The files are in [`wokwi/`](wokwi/README.md) and the wiring table is in [`wokwi/README.md`](wokwi/README.md).
- **Also in Tinkercad:** the original Tinkercad circuit and the group's recorded run are under Demo below.

Story page: https://dwijjoshi14.github.io/#/work/heat-management-system · Portfolio: https://dwijjoshi14.github.io/

---

## Demo

🎥 [Watch the system running in Tinkercad](https://drive.google.com/file/d/1VpTJ4co069IVP9ye21-jUlkiR7aFuhzc/view?usp=drive_link)

![Tinkercad Circuit](docs/circuit-screenshot.png)

### What to try in Wokwi

1. Press Start, then click the TMP36 breakout and move the temperature slider.
2. At the default 25 C the LCD reads `Temp: 24.8C` and `Fan: 0%`, and the strip is blue.
3. At 70 C the LCD reads `Temp: 69.7C` and `Fan: 70%`, and the strip turns yellow.
4. Open the Logic Analyzer panel and watch `D0` on pin D6 for the fan PWM duty.

The same files are in [`wokwi/`](wokwi/) if you want to run them in Wokwi for VS Code or the Wokwi CLI.

**Design notes:** Wokwi has no built in TMP36, so `wokwi/tmp36.chip.c` adds one with the sensor transfer function (0.5 V at 0 C, 10 mV per degree). The sketch is unchanged from `arduino/heat_management_system.ino`.

---

## Hardware Components

| Component | Role |
|---|---|
| Arduino Uno R3 | Main controller (ATmega328P, 16 MHz) |
| TMP36 Analog Sensor | Temperature sensing via ADC on A0 |
| DC Fan + PMOS Driver | PWM-controlled cooling actuator |
| 16×2 LCD Display | Real-time temperature and fan % readout |
| 80-LED NeoPixel Strip | Color-coded thermal state indicator |

---

## Simulation results

`python3 tools/simulate_thermal.py` runs the exact sketch logic in
closed loop around a first-order thermal plant: a 16 W heat load steps
on in a 25 C enclosure, the TMP36 reading goes through the Uno 10-bit
ADC, and the threshold bands drive the fan. Measured from that run, in
[`docs/simulation_results.json`](docs/simulation_results.json), the
enclosure warms through the low band, crosses 60 C into the high band
at 70 percent fan duty, and holds there at 64.7 C mean over the last
100 s of the run, peaking at 65.2 C.

![Closed-loop thermal simulation: temperature and fan duty](docs/thermal_simulation.png)

![Threshold control curve, inverted PMOS gate duty, and TMP36 ADC quantization](docs/control_curve.png)

![Circuit schematic with the pins from the sketch](docs/circuit.png)

`tools/simulate_thermal.py` draws the simulation and the schematic, and
`python3 tools/plot_control.py` draws the control curve. Both parse the
thresholds and fan values out of `arduino/heat_management_system.ino`,
so the figures always show the sketch's actual control law: threshold
switching with four bands. The right panel of the control curve is the
TMP36 conversion read through the 10-bit ADC, where one count is about
0.49 C. The fan supply and transistor part are chosen at build time for
the fan in hand.

## Control Logic

| Temperature | Fan Speed | LED Color |
|---|---|---|
| ≤ 30°C | OFF (0%) | 🔵 Blue |
| 30–60°C | LOW (47%) | 🟢 Green |
| 60–85°C | HIGH (70%) | 🟡 Yellow |
| > 85°C | MAX (100%) | 🔴 Red |

**Key implementation detail:** The fan is driven through a PMOS high-side transistor,
so the gate signal is inverted (`analogWrite(FAN_PIN, 255 - fanSpeed)`):
gate low turns the switch on. Writing the fan value directly would run
the fan hardest when the enclosure is coldest, which is the first bug
the simulation caught.

---

## Repository Structure

heat-management-system/
├── arduino/
│   └── heat_management_system.ino   # Full Arduino sketch
├── cpp/
│   └── logic_test.cpp               # Standalone C++ logic validator
├── docs/
│   ├── circuit-screenshot.png       # Tinkercad circuit diagram
│   ├── control_curve.png            # threshold curve + ADC quantization
│   ├── thermal_simulation.png       # closed-loop simulation run
│   ├── simulation_results.json      # simulation parameters and results
│   └── circuit.png                  # schematic from the sketch pins
├── tools/
│   ├── simulate_thermal.py          # closed-loop simulation + schematic
│   └── plot_control.py              # draws the control curve figure
├── wokwi/
│   ├── sketch.ino                   # Same sketch, runnable in Wokwi
│   ├── diagram.json                 # Uno, LCD, strip, TMP36 chip, logic analyzer
│   ├── libraries.txt                # LiquidCrystal, Adafruit NeoPixel
│   ├── tmp36.chip.c / .json         # Custom TMP36 chip with temperature slider
│   ├── wokwi.toml                   # Wokwi for VS Code and CLI config
│   ├── simulation.png               # Screenshot of the Wokwi run
│   └── README.md                    # Wiring table and run steps
└── README.md

---

## How to Run

**Arduino (Tinkercad or physical hardware):**
1. Open `arduino/heat_management_system.ino` in the Arduino IDE
2. Install libraries: `LiquidCrystal` (built-in), `Adafruit NeoPixel`
3. Wire components per the circuit diagram in `/docs`
4. Upload to Arduino Uno — or import into Tinkercad using the share link below

**Standalone C++ logic test:**
```bash
g++ cpp/logic_test.cpp -o logic_test
./logic_test --self-test   # 13 checks: band boundaries and TMP36 conversion
./logic_test               # or type a temperature to see the decision
```

**Tinkercad Simulation:**  
[Open in Tinkercad](https://www.tinkercad.com/things/igX56ItLXMR/editel?returnTo=%2Fdashboard%2Fdesigns%2Fcircuits&sharecode=s1t_jXN0cw4ySMpIfoLUnAYgQ14Vl8PguBWeMuE1_U8)

**Wokwi Simulation:**  
[Run it in Wokwi](https://wokwi.com/projects/484356379622019073) — the public project is saved and ready to run. The files are in [`wokwi/`](wokwi/) and the notes are in [`wokwi/README.md`](wokwi/README.md).

---

## What I'd Improve Next

- Replace threshold-based switching with a **PID controller** for smoother
  fan ramp-up and less oscillation near threshold boundaries
- Add a **moving average filter** on the ADC readings to reduce sensor noise
- Separate the Arduino sketch into proper `.h/.cpp` class files
  (TemperatureSensor, FanController, DisplayManager)
- Fit the thermal plant parameters to a measured enclosure step response
  and retune the bands against the fitted model

---

## CAD model and simulation

![Simulation](docs/simulation.gif)

Simulation tested: closed loop simulation settles at 64.73 C mean with a 65.15 C peak. The portfolio CAD model is in [`cad/`](cad/): a parametric CadQuery assembly with 47 named parts and 35,920 triangles ([`heat-management-system.glb`](cad/heat-management-system.glb), [`heat-management-system.step.gz`](cad/heat-management-system.step.gz)), designed, modelled and validated against its intended extents of 320 x 210 x 90 mm.

## Built With

`C++` · `Arduino` · `Tinkercad` · `Wokwi` · `PWM` · `ADC` · `LiquidCrystal` · `Adafruit NeoPixel`
