# E-CON5: sensors on the 3-pin port

HOME > E-CON5 reads sensors through an ESP32-C3 mini on the calculator's 2.5 mm jack.
**Not yet run on a calculator or on an ESP32.** The app and the box code were tested in the simulator, where a
pretend box runs the same protocol code. The sketch compiles for the ESP32-C3.

## Pieces

| What | Where |
| --- | --- |
| The app | `cgos/src/econ.c`, in the part `.CGECON.CGP` |
| The port driver, and the simulator's pretend box | `cgos/src/econ_link.c` |
| The protocol, shared by both ends | `cgos/econ_esp32/econ_core.h` |
| The sketch | `cgos/econ_esp32/econ_esp32.ino` |
| **Your sensors** | `cgos/econ_esp32/sensors.ino` |
| Test | `cgos/tests/econtest.py` |

## The app

Laid out after CASIO's E-CON5 for the CLAB: a **Preparation** tab and an **Analysis** tab (the left and right tab
keys switch them).

- **Top screen**: Setup, Start Measurement, a row each for CH1 to CH3 and Last Sampled Data. A channel is any
  number from 0 to 9999 on the box. Without a box it says "Box disconnected".
- **A channel** (OK or TOOLS): Sensor Menu (Custom Sensor, Information, Remove Sensor), Box Channel, Decimal
  Digits, Edit Value, Line Style, Line Color.
- **Setup**: Measurement Method, Sensor Information, Box Version, Wiring.
- **Measurement Method**: Type (Time-based or Manual), Unit, Duration, Frequency, Samples, Trigger. For n samples
  in y seconds set Duration, then Samples; Frequency follows. Trigger: a channel passing a level (Up, Down or
  Both), [OK], or a countdown. The box keeps the sample times.
- **Analysis**: the graph (up and down switch channels). TOOLS: Display Table, Analyze Graph (Trace), Graph View,
  Save Format (List or CSV), Start Measurement.
- **Lists** are filled by Save Format > List: time first, then a list per channel; the SUB row has the names.
  Overwrite starts at the last first list used (1 at first); Select First List changes it.
- On the 875 with OS 02.00, HOME has no E-CON5 (as CASIO's), so the app can't be opened there.

Not in ours: CASIO's data logger and sensor probes, the accelerometer, Setup Memory, standalone mode, the sensor
library, interval measurement, custom graphs and Advanced Function.

## Sensor files (.g4c)

A custom sensor turns the box's value x into a reading. New Custom Sensor opens Properties: Calibration, Name,
Quantity, Unit, Digits, Convert (y=ax+b, y=ax²+bx+c, y=a·ln(x)+b or your own y=f(x)) and its numbers, Confirm.
Calibration reads the box at two points (three for the quadratic) and asks what each one is.

The file is text, `<name>.g4c`:

    G4C1
    q=T
    unit=°C
    digits=2
    conv=0              0 ax+b, 1 quadratic, 2 ln, 3 f(x); a file without conv= is f(x)
    a=100
    b=-50
    c=0
    f=
    e=<f(x) as the calculator's editor keeps it, in hex>

`unit` and `q` are UTF-8. The app reads f(x) from `f`.

## Wiring

The fx-CG100's port is a 3.3 V port, which suits the ESP32-C3 (its pins take 3.3 V and no more). Still check it with a
meter once before you connect (first test, step 1): which contact sends is not confirmed, and nothing here has been
run on a calculator.

| Plug | Job | Goes to |
| --- | --- | --- |
| Sleeve | GND | ESP32 GND |
| Ring | the calculator sends | 1k, then GPIO20 (RX) |
| Tip | the calculator listens | 1k, then GPIO21 (TX) |

Sensors: 0 to 3.3 V on the ESP32's pins, never below 0 V. Sensor GND goes to ESP32 GND.

## The sketch

Arduino IDE with the "esp32" boards package (3.x). Open the folder `econ_esp32`, board "ESP32C3 Dev Module",
"USB CDC On Boot: Enabled". No other library.

Other pins: change `PIN_RX` and `PIN_TX` at the top of `econ_esp32.ino`, or build with
`-DPIN_RX=6 -DPIN_TX=7`.

`sensors.ino` has `float readChannel(int channel)`: return what that channel measures, or `NAN` for a number you
don't use. As shipped, channels 1 to 5 are GPIO0 to GPIO4 in volts. Keep it quick: it runs once per sample.
`MIN_INTERVAL_US` (1000) is the shortest interval the calculator may ask for; raise it for slow sensors.
The box only reads what you wire and code, so three channels need three inputs that `readChannel` answers for.

To change the sketch or the app, see [Changing the code](#changing-the-code).

## First test on the calculator

Only you copy to the calculator. Stop at the first step that fails and send a photo.

1. **Measure the port** with a serial test add-in that holds the
   port open and sends (`Serial.g3a`, built separately; it is not in this repository). E-CON5 opens the port only for a moment, so a meter can't read it there. Nothing but a bare 2.5 mm plug
   in the jack. Black probe on the sleeve, DC volts. Note tip and ring. Press 3 (sends for 20 seconds): the
   contact that drops is the calculator's TX; it should be the ring. It should read about 3.3 V. **Above 3.6 V, stop:
   don't connect the ESP32 directly.**
2. **Loop**: join tip and ring through 1k, press 2 in Serial. It should say OK.
3. Copy `CGOS.g3a` and **all** `.CG*.CGP` files of the same build to the calculator's storage (they are hidden
   files; on a Mac press Cmd+Shift+. to see them). `.CGECON.CGP` is E-CON5; without it the icon is grey.
4. Load the sketch on the ESP32-C3 by USB. The USB monitor says "E-CON5 sensor box ready".
5. Wire it as in the table, ESP32 powered by USB.
6. Open E-CON5. The top row should say Box: ESP32. With GPIO0 on 3V3 through 1k, CH1 reads about 3.1 to 3.3 V;
   on GND, about 0.
7. Set Duration 10 s and Samples 100, press Start Measurement, then look at the graph and table.

"Box disconnected": swap the two signal wires only after step 1 shows which one sends.

## Protocol

38400 baud, 8N1. Lines of text `words*XX\n`, XX the XOR of the characters before `*` in hex. The calculator asks,
the box answers. Values are thousandths (1.65 is `1650`), `-` for none. The commands are listed at the top of
`econ_core.h`. A damaged line is dropped and asked for again.

## Changing the code

This is for changing the sketch and the app. Making a sensor on the calculator needs no code (above). Each example
here was tried in the simulator; the slow sensor's sketch was only compiled. None has run on real hardware.

### ESP32: another sensor

`readChannel` in `sensors.ino` is the only thing to change for a sensor that answers at once. A channel number means
what you say it means, from 0 to 9999:

    if (channel == 6) return analogReadMilliVolts(0) / 1000.0f * 2.0f;   // GPIO0 behind a 1:1 divider

Return `NAN` for numbers you don't use. A value is sent with 3 decimals and must be within ±2,000,000. On the
calculator, set a row's Box Channel to the number.

**Pins.** `PIN_RX` and `PIN_TX` are at the top of `econ_esp32.ino` (20 and 21). Keep sensors off them. GPIO2, 8 and 9
also decide how the board starts, so don't let a sensor hold them low at power-on. Set up a sensor's pins or bus in
`sensorsBegin()`.

**Slow sensors.** The box reads the three channels one after another, and the calculator waits 80 ms for the answer.
A `readChannel` that stands and waits shows "Box disconnected". Start a reading, return the last one, and fetch the new
one when it is ready. For a DS18B20 temperature probe (libraries OneWire and DallasTemperature, data on GPIO5 with
4.7k to 3V3) as channel 10:

    #include <OneWire.h>
    #include <DallasTemperature.h>

    static OneWire oneWire(5);
    static DallasTemperature probe(&oneWire);
    static float lastC = NAN;
    static uint32_t askedAt;

    static void startReading()
    {
      probe.requestTemperatures();             // returns at once
      askedAt = millis();
    }

    void sensorsBegin()
    {
      probe.begin();
      probe.setWaitForConversion(false);
      startReading();
    }

    float readChannel(int channel)
    {
      if (channel >= 1 && channel <= 5)
        return analogReadMilliVolts(channel - 1) / 1000.0f;
      if (channel == 10) {
        if (millis() - askedAt >= 750) {       // the sensor has finished
          float c = probe.getTempCByIndex(0);
          lastC = c == DEVICE_DISCONNECTED_C ? NAN : c;
          startReading();
        }
        return lastC;
      }
      return NAN;
    }

On the calculator make a custom sensor with Convert y=f(x), f(x)=x and the unit °C. Such a value changes only every
750 ms, so measure it no faster than about once a second (the first value after a pause is the one from before the
pause). `MIN_INTERVAL_US` in `econ_esp32.ino` is the shortest interval the calculator may ask for; raise it if every
reading takes long (the calculator then says "Too fast for the box").

### The app: where things are

All of it is in `cgos/src/econ.c`.

| What | Where |
| --- | --- |
| The two tabs and what keys do on them | `econ_main` (views `PREPARATION`, `GRAPH`, `TABLE`), `tabs` |
| The top screen's rows | `enum R_...`, `main_draw` |
| A channel's Tools menu | `channel_menu` |
| Setup menu | `setup_menu` |
| Measurement Method page | `enum M_...`, `method_rows`, `method_draw`, `method_screen` |
| Measuring | `measure`, `timed`, `manual`, `wait_start` |
| Graph, table, Graph View | `graph_draw`, `table_draw`, `graph_view` |
| Custom sensors and calibration | `sensor_list`, `properties`, `calibrate`, `sensor_load`, `sensor_save` |
| Saved settings | the struct `S`, `defaults`, `pack`, `unpack_record` |
| Units, line styles, colours | `units`, `style_name`, `colour_name` |

Limits: `EC_MAX` (999 samples, a list's length), `EC_CH_MAX` (9999) and `EC_COLS` in `econ_core.h` (the box uses them
too); `NAME_MAX_`, `FILES_MAX` (64 sensor files), `LIVE_MS` (how often the top screen reads) and `QUIET_MS` (with no key
for so long it stops asking, so Auto Power Off can come) at the top of `econ.c`. The three channel rows are written out
in several places (`R_CH1..3`, `T_CH1..3`, the screen's layout), so changing `EC_COLS` is a large job, not a number.

A loop that waits while nobody presses a key must call `os_awake()` and wait with `os_key_wait_watch`, as `timed` does,
or the screen dims and the calculator switches off in a long run.

**Add a row to a menu.** A "Reset Setup" row under Setup. In `setup_menu`, add the text and raise the two 4s to 5
(`menu` holds at most 8 rows):

    static char const *const it[5] = { "Measurement Method", "Sensor Information", "Box Version", "Wiring", "Reset Setup" };
    int r = menu("Setup", it, 5, 0, main_draw);

and after the last `else if`:

    else if(r == 4 && ask_yes("Reset the setup?", "Yes", "No")) {
        defaults();
        for(int c = 0; c < EC_COLS; c++) channel_load(c);
        box_read();
    }

**Add a saved setting.** How long the calculator waits for the box, 80 ms as it is, as a "Reply wait" row in
Measurement Method. Every step:

1. The struct: add `wait_ms` to the line `uint16_t n, n_manual, countdown;`. In `defaults` add `S.wait_ms = 80;`.
2. Saving: in `pack`, `vp_u16(&w, S.wait_ms);` after the countdown's; in `unpack_record`, `t.wait_ms = vr_u16(&r);` at
   the same place, and `|| t.wait_ms < 20 || t.wait_ms > 2000` in the check below. Reading and writing must be in the
   same order. Raise the version in `vp_begin(&w, 2)` and `vr_begin(&r, VA_APP_ECON, 2)` to 3: an old record is then
   left alone and the settings start from the defaults once.
3. The row: add `M_WAIT` before `M_COUNT_` in the enum, `"Reply wait"` at the end of `name[]` in `method_draw`, and
   `mm_rows[mm_n++] = M_WAIT;` at both ends of `method_rows` (the Manual type returns early).
4. Showing it, in `method_draw`'s switch: `case M_WAIT: snprintf(v, sizeof v, "%d ms", S.wait_ms); break;`
5. Changing it, in `method_screen`: add `|| r == M_WAIT` to `number`, and before the last `else`:

        else if(r == M_WAIT) {
            v = S.wait_ms;
            if(edit_row(method_draw, x, y, &v, 20, 2000, first)) S.wait_ms = (int)v;
        }

6. Using it, in `ask`: `link_recv(r, size, S.wait_ms)`.

A new unit for custom sensors is one entry in `units[]` (at most 8 bytes in the calculator's characters, which
`unit_convert` turns from and to UTF-8 in the `.g4c` file).

**Texts in other languages.** A drawn text is looked up by its English in `cgos/lang/fr.tsv`, `es.tsv`, `pt.tsv`,
`it.tsv`, `nl.tsv` and `vi.tsv`: one line each, English, a tab, the translation. Add the lines for a new text (`Reply
wait`, `Reset Setup`). A text joined into a longer one needs `TR("...")` around it. `python3 cgos/tools/langpack.py
--check` lists what has no translation; it needs the OS image (`CG100_OS=`) to know the OS's own texts.

**Build and test.**

    ./build.sh cgos                      # -> cgos/CGOS.g3a and the part files, .CGECON.CGP among them
    cgos/sim/build.sh
    cgos/tests/run.sh --public econtest

Copy `CGOS.g3a` and **all** the `.CG*.CGP` files of one build together: they carry the same mark, and a part from
another build is refused. To see the app on the computer, run the simulator with a pretend box: `SIM_APP=econ
SIM_ECON="1.65,2.0,0.5"` (the variables are listed in `econ_link.c`), and `cgos/sim/page.py` shows it on a page.

### Both ends: a new command

The calculator asks and the box answers, one line each. The box's side is `ec_command` in `econ_core.h`, so the sketch
and the simulator's pretend box get a new command together. As an example, `U` for the box's uptime (it starts again
after about 71 minutes, when `micros` wraps). Before the `"X"` branch:

    else if(!strcmp(s, "U")) {
        snprintf(t, sizeof t, "U %lu", (unsigned long)(d->micros() / 1000000u));
        ec_put(d, t);
    }

The calculator's side, in `setup_menu` under Box Version, after the `Interval` line:

    char a[EC_LINE];
    int32_t up;
    if(link_begin() && ask("U", a, sizeof a) && a[0] == 'U' && ec_nums(a + 1, &up, 1) == 1)
        INFO("Up       :%ld s", (long)up);
    link_end();

A box with an older sketch answers `ERR what`, so check the first letter as here. A line holds `EC_LINE` (64) bytes.
Change the `ECON 2` answer to `?`, and the check for it in `box_read`, only when old and new can no longer talk.
Load the new sketch on the ESP32 and copy the new build to the calculator.
