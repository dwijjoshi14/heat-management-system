// TMP36 analog temperature sensor for Wokwi.
// Wokwi has no built in TMP36 part, so this chip outputs the real transfer
// function: 500 mV at 0 C, 10 mV per C. Click the chip to change the temperature.
//
// Transfer function and original custom chip pattern from the Wokwi community
// TMP36 example (MIT, Uri Shaked / wokwi.com, based on Ralf Schneider's chip).

#include "wokwi-api.h"
#include <stdlib.h>

typedef struct {
  pin_t pin_out;
  uint32_t temperature_attr;
} chip_state_t;

static void chip_timer_event(void *user_data) {
  chip_state_t *chip = (chip_state_t *)user_data;
  float temperature = attr_read_float(chip->temperature_attr);
  // TMP36: 0.5 V at 0 C, 10 mV per C.
  float voltage = 0.5f + 0.01f * temperature;
  if (voltage < 0.0f) voltage = 0.0f;
  if (voltage > 5.0f) voltage = 5.0f;
  pin_dac_write(chip->pin_out, voltage);
}

void chip_init(void) {
  chip_state_t *chip = malloc(sizeof(chip_state_t));
  chip->pin_out = pin_init("OUT", ANALOG);
  chip->temperature_attr = attr_init_float("temperature", 25.0f);

  const timer_config_t timer_config = {
    .callback = chip_timer_event,
    .user_data = chip,
  };
  timer_t timer_id = timer_init(&timer_config);
  timer_start(timer_id, 42, true);
}
