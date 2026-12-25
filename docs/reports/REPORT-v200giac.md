# REPORT v200giac: one CG100+ for everyone, giac as a file beside it

**There is one build now.** giac, the exact maths of calculators with the 15 MB storage, is `CGGIAC.CGP`, a file beside `CGOS.g3a` like the other parts. With it the answers are
the ones the giac build gave; without it CG100+ is the normal build as it was. No new loader is needed. Nothing at the start got slower, and no memory is taken until giac is asked.

**None of this was run on a real calculator.** It ran in the simulator and in the emulator with Casio's OS and the loader. Six checks for a calculator are on the device list.

| without giac's file | with it |
|---|---|
| ![](../shots/v200giac/quartic-without.png) | ![](../shots/v200giac/quartic-with.png) |
| ![](../shots/v200giac/integral-without.png) | ![](../shots/v200giac/integral-with.png) |

## A better path than the plan's, taken

The plan was giac as one more piece of CG100+'s own link. It is **a program of its own** instead, with a small fixed table of functions between the two
(`cgos/giac/giac_part.h`). What that gives:

- The core is the same whether giac's library was there when it was built or not. So the core that GitHub builds works with a giac file built elsewhere.
- An update of CG100+ needn't send giac's 3 MB again. It carries a mark of its own (`GIACRUN1`), which changes only when that table does.
- The loader doesn't know of it. The old 0.5.15, which refused the giac build, starts CG100+ with giac now.

docs/ARCHITECTURE.md, "giac", has the design and the ways it was compared with.

## How a moved file can't be run

The OS moves files about when storage is written, also by itself: the new suite makes it do so. There are too many writers to keep a list of, so there is none:

- giac's pages are mapped for the length of one question and no longer. Before each, the OS is asked where every 4 KiB of the file lies (765 of them, in more than ten pieces).
  After it the pages are gone. While giac runs nothing can write: it has no file calls.
- That is 47 ms for each question to giac. Keeping the pages between sums would save it, and would need to know of every write. Not done.
- The whole file is checked once before its first use (58 ms), and again after a cable session or when CG100+'s own file calls touched it. At the start nothing of it is read.

## Sizes and times

| | normal build before | giac build before | **now** | **now, with giac's file** |
|---|---|---|---|---|
| `CGOS.g3a` | 1,901,696 | 5,084,020 | **1,903,544** | the same file |
| all files together | 4,332,772 | 7,514,716 | 4,344,456 | **7,479,144** |
| HOME after a start | 672 ms | 751 ms | 672 ms | 672 ms |
| free heap at HOME | 3,202,356 | 5,044,024 | 3,200,256 | 3,200,256 |
| x²=9 in Calculate, first / again | 209 / 67 ms | 274 / 67 ms | 212 / 78 ms | 212 / 67 ms |
| a Python script, first / again | 105 / 54 ms | 299 / 184 ms | 105 / 54 ms | 107 / 57 ms |

Emulator, 45 million instructions a second. The core has 193,608 bytes left of its 2 MiB. (The 78 ms: without the file, storage is looked at once more for it each time Calculate is opened, so that
a file copied over is found.)

That was on the main of 24 Dec, 13:30. With what landed since (Geometry and Financial as `CGAPPS.CGP`, the new cursor): the core 1,795,972 bytes, 301,180 left; all files 4,376,248, with
giac's 7,510,936; HOME after 667 ms and 3,334,580 bytes free, with and without giac's file. The giac build of the same afternoon: 5,104,204 for its core, 7,534,952 in all.

| from EXE to the answer, first / again, ms | giac build | now |
|---|---|---|
| ∫ 1/(x⁴+1) | 500 / 300 | 530 / 330 |
| ∫ √x/(1+x) | 530 / 320 | 540 / 340 |
| ∫ √x/(1+x) from 0 to 1 | 2280 / 2090 | 2300 / 2110 |
| the quartic above | 830 / 620 | 860 / 650 |
| a limit that gives e | 270 / 70 | 320 / 120 |
| ∫ tan³x | 670 / 460 | 670 / 470 |
| ∫ 1/(sin x + cos x), the slowest of the list | 3570 / 2830 | 3260 / 2600 |

Short sums are 20 to 50 ms slower, long ones faster: giac's own work takes about 10 % less.

**Memory.** giac holds 307,200 bytes while it is open, and gives them back when a part needs room. The giac build ran from flash and so had 1.8 MB more free heap. Fifteen
heavy sums (∫ 1/(x¹²+1), ∫ x⁹eˣsin x, an equation of degree 8 and the like) ran in both builds: every picture is the same and none needed more than those 307,200 bytes.

## Point by point

| asked | what is there now | how it was checked |
|---|---|---|
| One core | `./build.sh cgos` makes the core, the parts and giac's file. `tools/build-giac.sh` makes that file alone; the second CG100+ is gone | 20 everyday sums and 15 heavy ones in the old giac build and the new one: the same pictures. `giac1test`, `v1giactest`, `partsgiactest` |
| The file in flash | above | `giacparttest`: moved by us with its old place written over, moved by the OS, a script that writes files, the variables, a delete: each between two sums. `v200usbtest`: a cable session that leaves, replaces, deletes or changes it |
| Without it | CG100+'s own answers, no message at a sum. System > Version > TOOLS > Exact Maths says what it is for and why it isn't there | missing, another version's, one bit wrong, cut off, 40 bytes long, at the start and swapped in while CG100+ runs; too little memory in two ways |
| AC | as main has it now (v200stop): the press itself stops giac, by a function of the table | `v200stoptest`, `giacparttest` |
| The loader | no change | 0.5.15, 1.0.0 and the newer test loaders |
| GitHub's machines | without giac's library everything else is built, and the core is the same bytes but for the build's name | `CG_NO_GIAC=1`, compared |
| parts.json | giac is listed with `"storage": "15 MB"`, not ticked by default, with its own mark | `giacparttest` |
| From the giac build | the old 5 MB file is replaced by the core; settings, history and files stay | done in the emulator: the old build with a history, the new files over it, started |

| | |
|---|---|
| ![](../shots/v200giac/version-tools.png) | ![](../shots/v200giac/exact-installed.png) |
| ![](../shots/v200giac/exact-missing.png) | ![](../shots/v200giac/exact-damaged.png) |

## Wrong on the way, found by the new suite

- **A damaged copy with the same header**, put in place while CG100+ ran, was used without a check. CG100+'s own file calls now say when they touched giac's file (`cg_file_watch`).
- **A file cut off to 40 bytes** was called "not installed". It is "damaged" now.
- **Python scripts could write over the parts.** `open('CGMATHS.CGP', 'w')` worked. A script can't open a `.CGP` file for writing, rename or delete it now (`py129test`).

## The error log

A record in `CG100P.LOG` says "normal" or "giac" as before. There is one build now, so "giac" means that giac was asked since CG100+ was started: what matters when a crash is looked into.

## What a test lost and got back

`v200usbtest` used the giac build as its add-in that runs from flash. CG100+ is never one now, but the guard for such add-ins stays in `lib/`. The test uses the small test add-in
HwBigF for it (EXE there opens the USB screen), and has five new checks for giac's file.

## Left

- `latecodetest.py`, which is in no run and needs a Go compiler on the path, passes 10 of 35: it stops at the Statistics notes, not at giac. Whether main has the same was not looked at.
- **A crash that is not new, and not giac's:** with no free memory at all, typing in Calculate stops CG100+ (`insert_item`, `cgos/src/math2d.c`). It takes a heap filled on purpose; the
  same without giac's file.
- **Whoever makes releases** has scripts that copy `CGOS-giac.g3a` and `parts-giac/`. Those are gone: `CGGIAC.CGP` lies beside the other parts.
- **The installer:** giac's file has its mark where the others have the set's number. It must be compared with `"mark"` in parts.json, or it would be sent again at every plug-in. That is
  written down in the format's description.
- **The SDK has the same `lib/`.** Changed here: `files.c`, `cg.h`, `codemap.c`, `codemap.h`, `cg100.cmake`, `coldlink.py`, `partsjson.py`; a comment in `usbguard.S`.

## The second merge with main (25 Dec)

Other jobs landed first, and some changed the same places. Both sides' work and tests are kept. What had to be brought together, not only put side by side:

- **USB.** Main's sessions with the cable (V200CABLE) no longer show Casio's pop-up and start from an empty page. After one, CG100+ looks at giac's file again, as before. HwBigF uses the
  new call and draws its screen again afterwards. `v200usbtest` has main's checks and the five for giac's file; the ones for an add-in's own file ask HwBigF, as above.
- **Version, TOOLS:** OS Update is main's (Casio's own), Exact Maths is the last item.
- **Sizes.** `sizetest` counts CG100+ without giac's file, which is a program of its own and changes only when giac does.
- **Found by main's new USB suite, mended:** without giac's file every opening of the search asked the OS for it again, one call each time. That is time for nothing, and with Remote on it
  took the calculator off the computer. "Not there" is kept now until the file may have come: after a cable session, after CG100+'s own file calls touched it, or when the Exact Maths
  page is opened.
- **`giacparttest`** presses a key now and then while it copies: on a dimmed screen the key wait rests now (V200POWER), and its calls go in there.
- **HwBig's and HwBigF's frames** in `v1hw_ref` are recorded again: `lib/` has some more static data, which moves the start of `_uram` on their screens.
- **Memory.** Main's `malloc` closes idle parts by itself now (V200REAL, `memroom.c`). giac's memory counts there too (`parts_idle`): it is given back like a part's while no sum runs.
  Before that landed, the merged build said "Memory ERROR" on opening 3D Graph after several other apps; `v200g3dboxtest` found it.
- **A long sum and the watchdog** (V200REAL, 20 s without a look at the keys): giac's sums are left alone by it, as main has it; AC stops them as before.
- **`v200powertest`,** "the point blinks": its pictures were taken 0.1 s before the blink changes, so a small shift in time failed it. They are taken in the middle now; the checks are the same.
- **Compiler flags:** `giac_fb.c` is in the symbolic maths' part, so it has that part's new ones.

**Note acted on** (25 Dec 03:08): the toolchain has a new gint, cu-365cb60. All four builds were made again with it, and the suites run on those.

**One check is below its baseline, and not by this job:** `v200powertest`, "HOME, no key yet": awake 4,629 µs a second, and 4,624 is the most it allows. Main measures 4,628.5 with the
new gint too, and so does the branch that brings that gint in. All suites were at their baselines with the gint before it. The limit was left alone: whoever owns it should say whether the new gint may cost that.

## For Criftal

Nothing seen.

## Branches in other repositories

None.
