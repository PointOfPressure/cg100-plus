# E-CON5: sensors on the 3-pin port

HOME's E-CON5 cell, which said "Coming in a future update", is now an app. How to use it, the wiring, the sketch and
the protocol: `docs/ECON5.md`.

- App in its own part, `.CGECON.CGP` (about 25 KB). Without it HOME's E-CON5 is grey. The core grew by under 1 KB.
- A sensor box (ESP32-C3 mini) answers for any channel number; what a channel measures is written in
  `cgos/econ_esp32/sensors.ino`. Three channels are measured at once.
- The screens follow CASIO's E-CON5 (its manual's pictures): Preparation and Analysis tabs, channel rows,
  Measurement Method, custom sensors with Properties and Calibration, graph, trace, Graph View and table.
- Sensors are `.g4c` files. Results go to Lists (Save Format > List) or CSV.
- The calculator only asks and the box only answers, and the box keeps the sample times.

## Checked

- `cgos/tests/econtest.py` (43 checks) against a pretend box in the simulator that runs the box's own protocol code.
- `latetest`, `noparttest`, `latecalltest`, `v200selftest`, `v200langtest`, `v200langtexttest`, `vnschtest` without the OS image, on this branch.
- The self-test has an E-CON5 check (it opens the app with the port kept shut).
- CGOS builds. The sketch compiles for `esp32c3` (boards package 4.0.0).

## Not checked

- Nothing has run on a calculator or on an ESP32. The port driver (`cgos/src/econ_link.c`) has no test but reading:
  its register values are OS 02.20's own, from the 3-pin port research.
- Which contact sends and at what voltage: measure before wiring.
- `partstest` (the emulator) has the new part but was not run.
