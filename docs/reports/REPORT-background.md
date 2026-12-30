# background: your own picture behind every screen

## In short

- **System > Display Settings > Background**: pick a PNG, BMP or JPEG from My files, or Off. It is off until somebody picks one.
- **Picture Level**, the row under it while a picture is on: Soft, Medium (the start) or Strong.
- Every screen has it, without a change in any app: `theme.c` puts the picture where the page is plain.
- **Light is untouched**, and so is everything with the + off. The picker says so when Light is on.
- **This has not run on a real calculator.** It was built for it and checked in the PC simulator only.

![Soft, Medium and Strong](../shots/background/levels.png)

![The rows](../shots/background/settings.png)

## How it works

- **Picking** (`backpick.c`) decodes the file once with the decoders that were there, crops and scales it to 396 x 224 and saves it
  unfitted, with a checksum, as `CG100P.BGP` (177,472 bytes) in the root. A start reads only that file. A damaged one is ignored.
- **Fitting** (`theme_back`) spreads a dark or pale picture out, then squeezes it into the shades next to the theme's page colour,
  so that the theme's own text keeps its contrast on it.
- **The two lists** and the decoding (`backpick.c`) are in the Documents part, `CGDOCS.CGP`, because with Notes the core was 648
  bytes over its limit. The file itself is written by the core: Casio's file calls can't see a part's memory
  (`latetest.py` found it). Without that part a picture chosen before still shows, and the two
  rows say that Documents isn't installed.
- **Drawing** (`theme_row`) uses the picture's pixel where the screen has the plain page colour. Bars, tabs, the selected row,
  menus and popups stay solid. Photos, documents and 3D graphs draw themselves and have no picture.
- The setting shares one number in `CG100P.CFG`: bit 0 is on, the rest is the level. It is value 107, the first of the
  file's new third part (bytes 128 to 143, with its own count and sum): Notes took the last place of the second. The third part is
  only written once it is used, so a setup without a picture keeps its 128 bytes.

| Level | Least contrast: text | red | graph and icon colours |
|---|---|---|---|
| Soft | 4.5 | 4 | 3 |
| Medium | 3 | 2.5 | 2 |
| Strong | 2 | 1.6 | 1.3 |

High Contrast and High Contrast Dark keep 7 for text and Soft's numbers for colours, at every level.

## Things to decide

1. **Medium and Strong go under 4.5**, the usual least for text. Soft keeps it, but on most screens the picture is then hard to see.
2. **Exam Mode doesn't switch the picture off**, and a picture can hold notes. `exam.h` could tell, but how CG100+ may use the
   exam record is already an open question in [REPORT-casio](REPORT-casio.md).
3. Interlaced PNG and compressed (RLE) BMP can't be read.

## Checked

All in the simulator or on the PC. Nothing here has run on a real calculator, and neither has the OS in the emulator.

- Calculator build: `CGOS.g3a` is 2,095,960 bytes, 1,192 under the limit, with Notes and the CAS app in it.
- `backpictest.py`, new: 4993 of 4993. Picking, Off, damaged files, Light, + off, the three levels, a calculator without the Documents
  part, older settings files, and every theme with the hardest pictures.
- With the CAS app merged, run as GitHub does (`public.py`, no OS image): noparttest 99 of 99, v210notestest 118 of 118, v210doctest 87 of
  87, settingstest 54 of 65 and v101settest 48 of 98. Each is what `public.txt` has; the rest of the last two needs the image or the
  emulator. v200animtest 165 of 167, as `public.txt` has (on this Mac its
  `cc` needs `-D_FORTIFY_SOURCE=0`, or the suite stops).
- latetest 483 of 483, but only its first part: the other two need Linux (478 of 478 on `casio-latest` before this).
- v210castest needs a simulator with Giac, which wasn't built here: not run.
- Before the CAS app was merged, with Notes: 13 more suites, none below `public.txt` or `casio-latest` without this. set2test
  stops without a score on this Mac, with and without this change. menunumtest is 588 of 588 in both, `public.txt` says 608.
- 30 suites with and without this, before Notes: 28 no worse, the other two counted rows from the bottom of Display Settings.
- No picture chosen: 2013 of 2026 screens are the same as before. The other 13 are Display Settings, with its new row.
  With a picture chosen, + off is the same on 322 of 322 screens, and Light on all but that row.
- Tests changed: v110mythemetest, v110mythemesheets, v200carettest, v200caretsheets, v200dimtest, v200hometiletest, v200onbtest. They
  go to a row of Display Settings from its bottom, and there is one more row now. What they check is the same.
- Every new text has its five translations (`langpack.py --check`).
- theme2test and costtest need Linux's `perf`: the speed on the calculator is not measured. On the Mac, colouring a frame with a picture took
  76 us instead of 47 (Calculate) and 266 instead of 130 (HOME), measured on the first trial.
