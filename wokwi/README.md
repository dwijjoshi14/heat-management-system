# Heat Management System: Wokwi circuit

Real, runnable Wokwi build of this project. It runs the same sketch as
`arduino/heat_management_system.ino` on an Arduino Uno with a TMP36, a 16x2 LCD,
an 80 pixel NeoPixel strip and a logic analyzer on the fan PWM pin.

![Heat Management System running in Wokwi at 70 C](simulation.png)

## Run it in Wokwi

[![Run in Wokwi](https://img.shields.io/badge/Wokwi-Run%20the%20circuit-0091DD?style=flat-square)](https://wokwi.com/projects/484356379622019073)

**Run the public project:** https://wokwi.com/projects/484356379622019073

This is a real Wokwi circuit you can press play on. Open the link and press the
green Start button; the wiring and sketch are already loaded.

To run the same files yourself in a blank Wokwi project:

1. Open the Wokwi Arduino Uno editor: https://wokwi.com/projects/new/arduino-uno
2. Copy `sketch.ino` into the sketch tab and `diagram.json` into the diagram tab.
3. Open the file menu (the three dots next to the tabs) and upload `libraries.txt`,
   `tmp36.chip.c` and `tmp36.chip.json`.
4. Press the green Start button.

Click the TMP36 breakout in the circuit and move the **Temperature (C)** slider.
The LCD shows the measured temperature and fan percent, and the strip changes color:

| Slider | LCD fan | Strip |
|---|---|---|
| 25 C | 0% | Blue |
| 45 C | 47% | Green |
| 70 C | 70% | Yellow |
| 100 C | 100% | Red |

Open the **Logic Analyzer** panel and watch `D0` (`FAN_PWM`) to see the PWM duty
on pin D6.

For Wokwi for VS Code or the Wokwi CLI, build the sketch first
(`arduino-cli compile --fqbn arduino:avr:uno --output-dir build .`) and point
`wokwi.toml` at the output.

## Wiring

| Part | Pin | Arduino Uno |
|---|---|---|
| 16x2 LCD (4 bit) | RS, E | D12, D11 |
| 16x2 LCD (4 bit) | D4, D5, D6, D7 | D5, D4, D3, D2 |
| 16x2 LCD | VSS, RW, K, V0 | GND |
| 16x2 LCD | VDD, A | 5V |
| 80 pixel NeoPixel strip | DIN | D9 |
| NeoPixel strip | VDD, VSS | 5V, GND |
| TMP36 chip | OUT | A0 |
| TMP36 chip | VCC, GND | 5V, GND |
| Logic Analyzer | D0 | D6 (fan PWM) |
| Logic Analyzer | GND | GND |

These match the sketch: `LiquidCrystal lcd(12, 11, 5, 4, 3, 2)`, `LED_PIN 9`,
`LED_COUNT 80`, `FAN_PIN 6` and `TEMP_PIN A0`.

## Notes on the simulation

- **TMP36:** Wokwi has no built in TMP36 part. `tmp36.chip.c` and
  `tmp36.chip.json` add one with the real transfer function (0.5 V at 0 C,
  10 mV per C). The slider covers -40 C to 125 C and starts at 25 C.
- **Fan:** Wokwi has no DC fan part, so the fan output on D6 is shown on the
  logic analyzer instead of a spinning fan. The sketch still sends the inverted
  PMOS signal (`analogWrite(FAN_PIN, 255 - fanSpeed)`), and the LCD shows the fan
  percent.
- **Libraries:** `LiquidCrystal` and `Adafruit NeoPixel`, listed in
  `libraries.txt`.

## Portfolio

Story page: https://dwijjoshi14.github.io/#/work/heat-management-system
