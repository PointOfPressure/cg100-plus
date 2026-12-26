# Licences

CG100+ (`cgos/`) is free software under the **GNU General Public License v3.0 or later** from 1.0.0
(`cgos/COPYING`). The add-in base (`lib/`) and everything else here unless a file or folder says otherwise is
under the **GNU Lesser General Public License v3.0 or later** (LICENSE, which builds on COPYING, the GPL v3).

CG100+ is linked with gint by Lephenixnoir, as changed in [gint-cu](https://github.com/PointOfPressure/gint-cu)
(`tools/get-toolchain.sh` names the commit). CG100+'s part `CGGIAC.CGP` is giac by Bernard Parisse (GPL-3.0-or-later) with a small start of our own (`cgos/giac/`); its
source as built: [khicas-cg100](https://github.com/PointOfPressure/khicas-cg100).

Exceptions:
- `cgos/mpy/` is MicroPython 1.9.4 (MIT, `cgos/mpy/LICENSE`) with changes (`cgos/mpy/CHANGES`), the interpreter of the Python app.
- `cgos/mpy129/` is MicroPython 1.29.0 (MIT, `cgos/mpy129/LICENSE`) with changes (`cgos/mpy129/CHANGES`), the interpreter of the Python app
  with the + on; the port to CG100+ (its files, clock and `open()`) is by Kin1009.
- `cgos/src/namefont.c` holds letters of Inter by Rasmus Andersson (SIL Open Font License 1.1, `docs/licences/Inter-OFL.txt`),
  used by the power-off picture with the User Name.
- `cgos/src/readfont_small.h`, `readfont_normal.h` and `readfont_large.h` (Smooth Text, `CGFONT.CGP`) are made from Inter by `tools/mkreadfont.py`:
  three sizes, two weights, moved to whole pixels, with signs of our own added. Copyright 2020 The Inter Project Authors
  (https://github.com/rsms/inter), SIL Open Font License 1.1 (`docs/licences/Inter-OFL.txt`); the changed letters are under the same licence.
- `cgos/assets/` holds reproductions of CASIO's OS artwork (HOME icons, tabs, status bar pieces), and many files under
  `cgos/tests/` and `docs/shots/` are screenshots of CASIO's OS taken for pixel comparison. They are © CASIO COMPUTER CO., LTD. and are
  **not** covered by the licences above. They're here so CG100+ can match the real calculator.
- The OS fonts are not included: CG100+ reads them from the calculator's own flash at run time. The simulator needs
  your own OS image (`CG100_OS=path/to/os-2.20.bin`), which is not included either.

CASIO, fx-CG100, ClassWiz and Graph Math+ are trademarks of CASIO COMPUTER CO., LTD. This project is not affiliated
with or endorsed by CASIO.
