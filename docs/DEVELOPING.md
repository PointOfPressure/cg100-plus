# Developing

    cgos/          CG100+ (src, assets, sim = the PC simulator, tests = the screen suites, hook = the OS power-off hook)
    lib/           the shared base every add-in is built on (lib/cg.h is the manual)
    lib/codemap.*  keeps an add-in's code pages mapped while the OS runs
    lib/fonts/     four fonts as PNG grids, made by tools/mkfont.py
    hello/ demo/   the smallest add-in, and one screen per piece of the base (./new-addin.sh copies hello/)
    lib/opt/       optional parts, linked only into an add-in that calls them (18-bit colour)
    colour18/      Colour18: 16-bit and 18-bit colour side by side (lib/opt's example)
    tear/          Tear: what the panel says about its refresh, and pictures sent in step with it or not (lib/panel.c)
    cucheck/ hwbig/ voxel/ badapple/    test and demo add-ins
    tools/         get-toolchain.sh, get-os-image.py, build-giac.sh, mkfont.py, ...
    docs/          PLAN.md, ARCHITECTURE.md, FORMS.md (one way to talk to every form), THEMES.md, ANIMATIONS.md, PYTHON.md, cudb.md (My files' format), PARTS-FORMAT.md,
                   img/ (the README's pictures), reports/ and shots/ (one per finished job)

Rules and checks for changes: ../AGENTS.md. Hardware background: cgdoom-cg100's
[PLATFORM.md](https://github.com/cheparukhin/cgdoom-cg100/blob/main/docs/PLATFORM.md).

## In the browser (GitHub Codespaces)

Nothing to install, on Windows, a Mac or a Chromebook: [open this repository in a Codespace](https://codespaces.new/PointOfPressure/cg100-plus). It is a Linux
machine at GitHub with an editor and a terminal. Making it takes some minutes, once: it gets the packages and the toolchain (`.devcontainer/`). Then, in its terminal:

    cgos/sim/page.py                          # the simulator: its page opens beside the code, with the screen and the keys
    ./build.sh cgos                           # the add-in: cgos/CGOS.g3a and its parts, cgos/CG*.CGP
    cgos/tests/run.sh --public cqtest         # one suite; without a name all of them (over an hour on 2 cores: GitHub runs them for a pull request)

- **The page.** After an edit run `cgos/sim/build.sh` in a second terminal, then press Run again: the same keys, in the new code. The keys under the screen are
  what the simulator takes, so they can go straight into a report or a test. Every press starts from HOME again, so files saved are only kept while the keys that saved them are there.
- **It looks a little different from the calculator.** CASIO's fonts can't be published. Without them the simulator uses a stand-in made from this repository: some
  letters and pictures differ, and some are small boxes. With your own OS image (see "The simulator's OS image") they are right.
- **Onto the calculator.** Put the files of one build in one zip, find it in the list of files on the left, right-click it and choose Download:

      python3 -m zipfile -c cgos/build-cg/cg100-plus.zip cgos/CGOS.g3a cgos/CG*.CGP

  Unpack it and copy `CGOS.g3a` and all the `CG*.CGP` files to the top folder of the calculator ("Put it on the calculator" below). Always all of them: the core and
  its parts must come from the same build. `CGGIAC.CGP` isn't made there ("With giac" below).
- **Your changes.** When you commit, the editor offers to make a fork of your own, and a pull request from it.
- **The hours are yours.** GitHub gives every personal account some free hours a month; the project neither pays nor sees them. The smallest machine (2 cores) is
  enough and uses them slowest. Stop the Codespace when you are done (github.com/codespaces): it also stops by itself after a while.

The page works on any PC with the simulator, too: `cgos/sim/page.py`, then open the address it prints.

## Build

    tools/get-toolchain.sh          # once, and again after a pull (it does only what changed)
    ./build.sh cgos                 # -> cgos/CGOS.g3a

`build.sh` uses `$CG_TOOLCHAIN`, else `$CG100_TOOLCHAIN`, else `~/.local/share/cg100-toolchain`. ccache is used if it is
installed: a rebuild after an edit then takes seconds.

What every checkout on the computer shares is in `~/Library/Caches/cg100` (Linux: `~/.cache/cg100`; `tools/cgcache.py stat` lists it):
packed blocks, and a copy of GCC's link-time cache (`build-cg/lto`) for each add-in's first link in a new folder. Everything in it is
found by the hash of what goes in, or compared by GCC, so the add-in is the same with and without it; it can be deleted at any time,
and `CG_NO_CACHE=1` does without. A build with a `$HOME` of its own uses the user's ccache too. All checkouts together keep
as many programs busy as there are CPUs (`CG_CPUS`; 0: no limit): one build at a time (`CG_BUILDS`) with the CPUs that are free, and
`CG_SUITES` suites (three for each eight CPUs) with what they start. More wait for their turn. What a suite compiles for itself goes
through ccache by `tools/cc/gcc`, first in PATH while suites run (`CG_NO_CCACHE=1`: not).

**The toolchain by hand** (another system, or to change it): build
[cgdoom-cg100](https://github.com/cheparukhin/cgdoom-cg100)'s with its `tools/build-toolchain.sh`, then in a
[gint-cu](https://github.com/PointOfPressure/gint-cu) checkout, at the commit `tools/get-toolchain.sh` names,
`./cu-build.sh <toolchain prefix>`. Point `CG_TOOLCHAIN` at the prefix. The base refuses any other gint.

**With giac** (for calculators with 15 MB storage): in a
[khicas-cg100](https://github.com/PointOfPressure/khicas-cg100) checkout next to this one, with the toolchain at
`./toolchain` (a symlink is fine), `make VARIANT=light core`. Then turn it on here:

    CG_WITH_GIAC=1 ./build.sh cgos

That also makes `cgos/CGGIAC.CGP`, a part like the others (`tools/build-giac.sh` makes it alone). It is off by default: a
plain `./build.sh cgos` leaves the file out, and CG100+ then uses its own CAS. `CG_GIAC` points at another `giaccore`.

**Size.** CG100+ is a core, `CGOS.g3a`, and parts, files of their own beside it (`CG*.CGP`): [ARCHITECTURE.md](ARCHITECTURE.md) says how that works and
how to add one. The core may be 2 MiB (2,097,152 bytes, `ROM_K` in `cgos/CMakeLists.txt`); the build stops above it, and prints the sizes of the core, the parts and
all of it. A new subject is a part and has no limit but the storage. (The Casio Unlocked loader copies up to 3,633,152 bytes to RAM; what it copies, the heap loses.
It runs a larger file from flash. `cgos/tests/loadertest.py` checks the built file.) Other add-ins get 2 MiB unless they say `ROM`.
Some tables and text of the core are in it packed too (`LATE` in `cgos/CMakeLists.txt`, the packs that are in no `PARTS` file) and unpacked on first use: a
function in those files that another file calls says `LATE(name);` first (`cgos/src/coldstr.h`; `tests/latetest.py` finds
one that forgets). Unpacked they are static RAM, which has 512 KiB in all: `_euram` in the map file stays under 0x08180000. The ones named under `HEAP` have
addresses of their own and get pages of the heap there, all at the start (`lib/codemap.c`). Nothing outside a pack's own files may keep a pointer into it.
`tests/latecodetest.py` runs the parts in the emulated calculator with a strict model of its caches; `tests/latecalltest.py` checks where every call in the
built add-in goes: run it after a change to the link. `tests/partsmeasure.py` prints the sizes, the free heap and the opening times.

## The simulator's OS image

The simulator (`cgos/sim/build.sh`, then `cgos/sim/build/sim`) draws with Casio's own fonts, read from the
OS 02.20 image. That image can't be published, but `tools/get-os-image.py` takes it out of CASIO's free updater
(Python 3, nothing else; the .exe is only read, never run, on any OS):

    curl -L -o cg100-update.exe 'https://tiplanet.org/modules/archives/download.php?id=5369537'
    python3 tools/get-os-image.py cg100-update.exe ~/os-2.20.bin
    export CG100_OS=~/os-2.20.bin
    cgos/sim/build.sh && SIM_APP=os cgos/sim/build/sim HOME 1 1 PLUS 2 EXE > out.ppm

The updater is CASIO's "fx-CG100 OS Ver.2.20 Update.exe" (12,958,432 bytes; TI-Planet keeps a copy, or get it
from CASIO's site). The script checks the image's SHA-256 (1413bb39...) and says OK.

## The README's pictures

`python3 tools/readme-pictures.py` takes all of them again from this checkout (with `CG100_OS` set as above) and deletes those the README no longer
shows. The keys for each are in the script. Run it after a change that shows on one of them, and look at every picture. The first one is rendered from a
3D model that isn't in the repository: without it, that picture stays as it is.

## Put it on the calculator

Plug the calculator in, choose USB flash drive mode, copy `cgos/CGOS.g3a` and the `cgos/CG*.CGP` files to the top folder and eject.
Then HOME, TOOLS, pick the add-in, EXE.

## Drive a running add-in from the laptop

    cg100-remote shot                    # screenshot of the calculator -> PNG path
    cg100-remote DOWN DOWN OK shot=x.png # press keys in turn, then a screenshot
    cg100-remote hold=RIGHT:800 wait=500 # hold a key, pause
    cg100-remote keys                    # the key names

Works in every add-in built on the base while it runs with the cable in (its first key wait opens
the link; DEL at launch or `cg_remote = false` skips it). The link stays open only while a
cable is in: with none it is closed (the USB module draws current). It cannot start an add-in or copy
a new build: launching (HOME, TOOLS, EXE) and USB flash drive mode are still done by hand.

**In CG100+, choose it once: HOME > Link > When plugged in > Remote** (2.0.0; it is kept). With the default, Ask, the cable is for
USB Flash and OS Update, and a computer sees nothing before one of them is picked. `cg100-remote log` also prints who had the
cable, and when. How it all fits: [ARCHITECTURE.md](ARCHITECTURE.md), "The USB cable: one owner".

## What the base gives an add-in (lib/cg.h)

- `cg_init()` / `cg_quit()`: calculator check, code-page protection, a millisecond clock.
- Keys: `keys_update()` once a frame, then `key_down`, `key_pressed`, `key_released`,
  `key_repeat`; `key_wait()` for menus. As on Casio's OS only the cursor keys and DEL
  auto-repeat (500 ms, then every 125 ms), and a key held through a slow step waits its
  delay again instead of firing at once (cg.h: KEY_REPEAT_*, KEY_STALL_MS).
- Battery (BAT1): `key_wait()` sleeps until the clock's next tick between key scans
  (`cg_idle()`); the clock ticks every 4 ms unless `cg_tick_ms()` slows it (CG100+: 16 ms);
  gint's own key timer (for getkey, unused here) is stopped; `cg_update_rect()` sends one
  box of the VRAM to the display (a blinking cursor) instead of a whole frame.
- Text: `font_s`, `font_m`, `font_l`, `font_mono` with Greek and maths symbols;
  `text`, `text_center`, `text_right`, `text_wrap`.
- Screens: `ui_frame`, `ui_hint`, `ui_menu`, `ui_message`, `ui_confirm`.
- Files: `file_read`, `file_write`, `file_size`, `file_delete`; `save_read` / `save_write`
  with a checksum.
- Images: put a PNG in the add-in's `assets/`, list it under `ASSETS` in `CMakeLists.txt`,
  declare `extern bopti_image_t img_<name>;`, draw with `dimage` / `dsubimage` (gint).
  `assets/fxconv-metadata.txt` in demo/ is the pattern to copy. 1-bit transparency.
- 18-bit colour (optional): `cg_colour18_begin()`, 0xRRGGBB pixels into its buffer, `cg_colour18_update()`,
  `cg_colour18_end()`: 262,144 colours for 1.5 times the bytes a frame (cg.h; `colour18/` is the example). Not yet
  seen on a real calculator.
- Emergency exit from any add-in: hold SHIFT + 7 + 3 + AC for 2 s.
- Safe start: hold DEL while launching (the OS keeps its own exception table; no clock change, no USB link).

## Rules that differ from fx-CG50 guides

- Old fx-CG50 `.g3a` files do not run. Only add-ins built with this gint fork do.
- Quit by returning from `main()`. Never `gint_osmenu()`, `gint_poweroff()`,
  `gint_set_quit_handler()`, and never gint's `getkey()` / `keydown()`.
- Screen 396 x 224, colours RGB565: `C_RGB(r, g, b)`, each 0-31.
- Keep big arrays out of globals: static data shares 512 KiB with gint. `malloc` them
  (about 6 MiB free).
- File calls hand control to the OS: never per frame. Redraw the whole screen afterwards.
- 16/32-bit reads from odd addresses crash (address error).
- Binary limit: see Size above. File names 8.3.
