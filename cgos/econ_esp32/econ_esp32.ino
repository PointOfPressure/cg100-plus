/* E-CON5's sensor box: an ESP32-C3 mini that measures and sends the values to CG100+'s E-CON5 app over the
   calculator's 2.5 mm jack. What a channel number measures is in sensors.ino; the protocol is in econ_core.h; wiring
   and first test in ../../docs/ECON5.md.

   Arduino IDE or arduino-cli with the "esp32" boards package (3.x); board "ESP32C3 Dev Module", with "USB CDC On Boot"
   Enabled so that the USB monitor works. No other library.

   MEASURE BEFORE YOU WIRE. The ESP32-C3's pins take 3.3 V and no more, and the calculator's TX voltage has not been
   measured yet. */

#include "econ_core.h"

/* ---- Change these to fit your board (GPIO numbers) ---- */
#ifndef PIN_RX
#define PIN_RX 20            /* from the calculator's TX (ring), through 1k */
#endif
#ifndef PIN_TX
#define PIN_TX 21            /* to the calculator's RX (tip), through 1k */
#endif
/* the shortest time between samples the calculator may ask for, in microseconds: raise it for slow sensors */
#ifndef MIN_INTERVAL_US
#define MIN_INTERVAL_US 1000
#endif

static HardwareSerial calc(1);
static ec_dev_t dev;
static uint32_t nowUs() { return micros(); }

void setup()
{
  Serial.begin(115200);      // the USB monitor
  calc.begin(EC_BAUD, SERIAL_8N1, PIN_RX, PIN_TX);
  sensorsBegin();
  dev.min_us = MIN_INTERVAL_US;
  dev.read = readChannel;
  dev.micros = nowUs;
  ec_init(&dev);
  Serial.println("E-CON5 sensor box ready");
}

void loop()
{
  while (calc.available()) ec_rx(&dev, (char)calc.read());
  ec_poll(&dev);
  int c;                     // the serial port has its own buffer: this does not wait
  while (calc.availableForWrite() > 0 && (c = ec_tx(&dev)) >= 0) calc.write((uint8_t)c);
}
