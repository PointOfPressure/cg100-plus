# CG100+'s mpm

The menu of the [Casio Unlocked loader](https://github.com/PointOfPressure/cu-loader) (the `mpm.bin` CG100+ is
started from), redrawn in the style of **the external mpm**. Two different things share the name:

- **CG100+'s mpm**: this folder. The Casio Unlocked loader, compiled from its source as it is, with its `menu.c`,
  `draw.c` and `nav.c` replaced by ours. Finding, loading, mapping and starting add-ins is the loader's code, so
  exit codes 3 and `0x40 + n` (CG100+'s add-ins on HOME), add-ins run from flash, the hand-over to CASIO's apps and
  the power-on start all stay as they are.
- **The external mpm**: a separate project (a fork of MPM, 1.2.2b2). Only its look was taken: icon grid
  or list, dark and light theme, ADD-IN INFO, SETTINGS, the `mpm.cfg` format. Its logo is not used, and none of its
  code: the drawing code here was written for this menu.

Two files go on the calculator:

- `mpm.bin`: loader and menu.
- `SYSTEM.g3a`: hidden helper that writes `mpm.cfg` when a setting changes. Without it everything else runs, but
  settings can't be saved. The external mpm has a helper of the same name; this one replaces it and is not compatible.

## Keys

Arrows and EXE start an add-in, VARS shows its info, SETTINGS opens the settings, CATALOG starts the shortcut
add-in, BACK / HOME / TOOLS leave.

## Build

    CG_TOOLCHAIN=<toolchain> ./build.sh                     # -> build/mpm.bin; clones cu-loader at f95c5df
    cd .. && CG_TOOLCHAIN=<toolchain> ./build.sh mpm-menu/system    # -> mpm-menu/system/SYSTEM.g3a

`build/loader.bin` is the same loader with its own menu, for comparison.

## Test

    EMU=<emulator source> CU_OS=<Casio Unlocked's OS 02.00 image> test/run.sh [test name]

Needs the CG100 emulator's Go source. The OS image is CASIO's: never commit it.

The tests run in the emulator, with OS 02.00; the menu has also run on a real model 875 (OS 02.00) since 21 Dec 2026. Not run: OS 02.20 (its three extra OS addresses in
`ui.c` were found by matching machine code), a real USB transfer (the test answers for the OS's USB calls),
closing the Select Connection Mode box (the emulator has no USB hardware).

CG100+ itself does not run in this test set-up: it asks for the OS's power-off within a second of starting and the
emulator then shows a System ERROR. The unchanged loader does the same; the cause is not found.

## Licence

The loader is Casio Unlocked's, LGPL-3.0-or-later; this folder is under the same licence.
