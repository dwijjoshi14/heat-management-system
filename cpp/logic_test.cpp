#include <cmath>
#include <cstring>
#include <iostream>
using namespace std;

// Standalone check of the threshold decisions in the Arduino sketch.
// Interactive:  ./logic_test            (type a temperature)
// Automated:    ./logic_test --self-test

string getFanLevel(float temp) {
  if (temp > 85) return "MAX (100%)";
  if (temp > 60) return "HIGH (70%)";
  if (temp > 30) return "LOW (47%)";
  return "OFF (0%)";
}

string getLEDColor(float temp) {
  if (temp > 85) return "RED    - Critical";
  if (temp > 60) return "YELLOW - Hot";
  if (temp > 30) return "GREEN  - Warm";
  return "BLUE   - Safe";
}

// TMP36 conversion exactly as the sketch codes it.
float tmp36FromAdc(int raw) {
  float voltage = raw * (5.0f / 1023.0f);
  return (voltage - 0.5f) * 100.0f;
}

int selfTest() {
  int checks = 0, failures = 0;
  auto expect = [&](const char* name, bool ok) {
    checks++;
    if (!ok) { failures++; cout << "FAIL " << name << endl; }
  };
  // Band boundaries: a threshold value itself stays in the lower band.
  expect("30C is OFF", getFanLevel(30) == "OFF (0%)");
  expect("30.1C is LOW", getFanLevel(30.1f) == "LOW (47%)");
  expect("60C is LOW", getFanLevel(60) == "LOW (47%)");
  expect("60.1C is HIGH", getFanLevel(60.1f) == "HIGH (70%)");
  expect("85C is HIGH", getFanLevel(85) == "HIGH (70%)");
  expect("85.1C is MAX", getFanLevel(85.1f) == "MAX (100%)");
  expect("25C is blue", getLEDColor(25).rfind("BLUE", 0) == 0);
  expect("45C is green", getLEDColor(45).rfind("GREEN", 0) == 0);
  expect("70C is yellow", getLEDColor(70).rfind("YELLOW", 0) == 0);
  expect("95C is red", getLEDColor(95).rfind("RED", 0) == 0);
  // TMP36: 0.75 V is 25 C, which the 10-bit ADC reads as count 153 or 154.
  expect("ADC 153 reads near 25C", fabs(tmp36FromAdc(153) - 25.0f) < 0.5f);
  expect("ADC 0 reads -50C", fabs(tmp36FromAdc(0) + 50.0f) < 0.01f);
  expect("one ADC count is about 0.49C",
         fabs((tmp36FromAdc(154) - tmp36FromAdc(153)) - 0.489f) < 0.01f);
  cout << checks << " checks, " << failures << " failures" << endl;
  return failures == 0 ? 0 : 1;
}

int main(int argc, char** argv) {
  if (argc > 1 && strcmp(argv[1], "--self-test") == 0) return selfTest();
  float temp;
  cout << "Enter temperature (C): ";
  if (!(cin >> temp)) return 1;
  cout << "\nFan Level : " << getFanLevel(temp) << endl;
  cout << "LED Color : " << getLEDColor(temp) << endl;
  return 0;
}
