/* YOUR SENSORS GO HERE. This is the only file to change.

   The calculator asks for a channel by its number; return what that channel measures now. The number is yours to give
   a meaning to: a pin, an input of a multiplexer, an I2C sensor, anything. Return NAN for a number you don't use.
   The calculator then puts the value through the sensor's f(x) (the .g4c file), so returning volts and doing the
   maths on the calculator works, and so does returning the finished value with f(x)=x.
   Keep it quick: it is called once for each sample. The shortest interval the calculator may ask for is MIN_INTERVAL_US
   in econ_esp32.ino.

   As it comes: channels 1 to 5 are the pins GPIO0 to GPIO4, in volts, so the calculator's CH1 to CH3 start on GPIO0
   to GPIO2. An ESP32-C3 pin takes 3.3 V and no more, never below 0 V, and reads well only up to about 3.1 V.
   GPIO2 also decides how the board starts: a sensor that holds it low at power-on can stop it starting. */

void sensorsBegin()
{
}

float readChannel(int channel)
{
  if (channel >= 1 && channel <= 5)
    return analogReadMilliVolts(channel - 1) / 1000.0f;

  // For example, more channels:
  // if (channel == 10) return temperatureSensor.readTemperature();   // already in degrees: f(x)=x
  // if (channel >= 100 && channel < 108) return readMux(channel - 100);
  return NAN;
}
