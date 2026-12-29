# Heat Management System

A real-time temperature-controlled cooling system built on Arduino Uno,
simulated in Tinkercad Circuits. The system reads ambient temperature via
a TMP36 sensor and responds by adjusting fan speed, updating an LCD display,
and changing an 80-LED NeoPixel strip color — all driven by threshold-based
PWM control logic.

> **Group Project** — MTE301 (Programming for Mechatronics), Toronto Metropolitan
> University, Fall 2025.  
> Team: Dwij Joshi · Abed Alabbar · Mueez Ahmad Nauman · Melika Olfatian

## Live demo: run it in Wokwi

[![Run in Wokwi](https://img.shields.io/badge/Wokwi-Run%20the%20circuit-0091DD?style=flat-square)](https://wokwi.com/projects/484356379622019073)

**Run it in Wokwi:** https://wokwi.com/projects/484356379622019073

This is a real Wokwi circuit you can press play on. It runs the same sketch as `arduino/heat_management_system.ino` on an Arduino Uno with a TMP36 on A0, the 16x2 LCD, the 80 pixel NeoPixel strip and the fan PWM on D6.

[![Heat Management System running in Wokwi at 70 C](wokwi/simulation.png)](https://wokwi.com/projects/484356379622019073)

- **What is real:** the Arduino sketch, the TMP36 transfer function, the LCD, the NeoPixel strip and the PWM duty on D6, all running in the Wokwi simulator.
- **What is simulated:** the whole circuit is simulated; no physical board is connected. Wokwi has no DC fan part, so the fan output is shown on the logic analyzer and through the LCD percent readout instead of a spinning fan.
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

**Honest notes:** Wokwi has no built in TMP36, so `wokwi/tmp36.chip.c` adds one with the real transfer function. Wokwi has no DC fan part, so the fan output on D6 is shown on the logic analyzer instead of a spinning fan. The sketch is unchanged from `arduino/heat_management_system.ino`.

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

## Figures

![Threshold control curve, inverted PMOS gate duty, and TMP36 ADC quantization](docs/control_curve.png)

![Circuit schematic with the pins from the sketch](docs/circuit.png)

`python3 tools/plot_control.py` (matplotlib) draws both. It parses the
thresholds and fan values out of `arduino/heat_management_system.ino`, so the
curve is the sketch's actual control law: threshold switching, not PID. The
right panel is the TMP36 conversion the sketch uses read through the Uno's
10-bit ADC, where one count is about 0.49 C. The schematic shows the design
as described, including the PMOS high-side switch; the Wokwi build has no
fan or PMOS part and shows the D6 PWM on a logic analyzer instead, and no
transistor part number or fan supply voltage is recorded in this repo.

## Control Logic

| Temperature | Fan Speed | LED Color |
|---|---|---|
| ≤ 30°C | OFF (0%) | 🔵 Blue |
| 30–60°C | LOW (47%) | 🟢 Green |
| 60–85°C | HIGH (70%) | 🟡 Yellow |
| > 85°C | MAX (100%) | 🔴 Red |

**Key implementation detail:** The fan is driven through a PMOS high-side transistor,
which requires an inverted PWM signal (`analogWrite(FAN_PIN, 255 - fanSpeed)`).
Getting this wrong causes the fan to run backwards — one of the first bugs we caught
in simulation.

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
│   └── circuit.png                  # schematic from the sketch pins
├── tools/
│   └── plot_control.py              # draws the two docs figures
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
./logic_test
# Enter any temperature value to verify fan/LED decisions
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
- Build a physical prototype to validate thermal lag behavior

---

## Built With

`C++` · `Arduino` · `Tinkercad` · `Wokwi` · `PWM` · `ADC` · `LiquidCrystal` · `Adafruit NeoPixel`
