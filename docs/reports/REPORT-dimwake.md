# DIMWAKE: the screen stays dim after a key (27 December 2026)

**This fix has not run on a calculator.** It passed in the emulator with CASIO's OS 02.20, and its light code is checked on a PC.

## Seen

On a real fx-CG100 (model 875, OS 02.20): the screen dims by itself, a key does not bring the light back, and off (SHIFT AC) and ON
leave it dim too.

## Found

Two faults, either of which looks like that:

1. `backlight_init()` (lib/backlight.c) took the light as it was as the normal level. Read while dimmed or dark, every later "back on"
   went to dim. `power_off()` (cgos/src/keywait.c) also dropped its `dimmed` mark without touching the light.
2. **The OS's own user level can become 0**, which is no setting (they are 1 to 5). OS 02.20's PowerOff(0) begins by copying the applied level
   onto the user's, and the applied one is 0 while the light is dimmed. `lib/power.c` guards CG100+'s own way off against that, but an off
   from CASIO's HOME or the add-ins menu isn't guarded. With 0 there, `backlight_init()` gave up, so CG100+ never touched the light again,
   and leaving CG100+ or switching on set level 1. In the emulator, with that byte set to 0 by hand, ON gave duty 0x4B (level 1; level 3 is 0xD2)
   and two keys didn't change it.

How the level became 0 on the real calculator was not seen, so which of the two it was isn't proven.

## Changed

- `backlight_init()`: a light that is dimmed or off comes back on, at the level before it, else the OS's own. A user level of 0 becomes 3, the
  OS's own default. Any other value outside 1 to 5 is left alone, as before.
- `backlight_set()`: its level is the one to come back to.
- `cg_power_off_with()` (lib/power.c): the same repair before the OS switches off, so that ON finds a real level.
- `power_off()`: wakes the light if the tick dimmed it since ON.
- All of it only on OS 02.20.0000, whose addresses are known, as before.
- lib/backlight.c, lib/backlight.h and lib/power.c are also in cg100-sdk: the same change is needed there.

## If the light is still weak after this

Once the OS has switched off with level 1 applied, its user level is 1, which is a setting somebody may have chosen, so nothing changes it.
System > Backlight Level sets it back to 3 once.

## Checked

- `bat1test.py`: lib/backlight.c on the PC with both kinds of display, 49 of 49 light checks: dimmed, dark, a level of CG100+'s own, a user level
  of 0, of 1 and of 9.
- In the emulator with OS 02.20, on both kinds of display: the light comes back, also after the automatic off and with the OS's own
  level at 0.
- `CGOS.g3a` and `EACT.g3a` build. Not run: a calculator.
