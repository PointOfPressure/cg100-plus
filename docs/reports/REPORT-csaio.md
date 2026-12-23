# csaio: eActivity, System, Link, a password, and more maths

## In short

- **eActivity**: a new add-in (`EACT.g3a`) for pages with text, calculations, pictures and strips that open other apps.
- **A password** for CG100+, asked at the start and after `ON`, with a recovery code.
- **Link** on HOME: shows whether a cable or a computer is there, and starts USB Flash or OS Update.
- **System** drawn again: a list with pictures, and each row's value beside it.
- **Simultaneous > Any** (2 to 6 letters, any kind of equation) and **whole numbers up to 2700 digits**.
- **Femboy Dark**, a picture for every Question type, and `TOOLS` and `SETTINGS` while typing.
- **Memory** is a file explorer with a text editor ([REPORT-memfiles.md](REPORT-memfiles.md)).
- **Science** on HOME: Chemistry and Biology from `main`, in one app.
- **Python 1.29** with files and time, with the + on ([REPORT-py129.md](REPORT-py129.md)).
- **Everything on `main` up to 9522766b is kept**: Country, off and on at once, 3D Graph, the six languages, Python, Recent, undo, the power times. A few
  screens look different or sit somewhere else. The table below lists each one.
- **This merged version has not run on a real calculator.** Everything here was checked in the PC simulator.

How to use each part, with pictures: [docs/csaio](../csaio/README.md).

## What this replaces

These are choices, not fixes, and each is separate. If you prefer the screen on `main`, say which and it can go back.

| On `main` | Here | Where |
|---|---|---|
| System's list and pages | our list and pages; every setting is still there | `sysapp.c` |
| Database on HOME | gone from HOME. Periodic Table is an app, Chemistry and Biology are in Science, the constants are in CATALOG > Sci Constants, Formulae is a CATALOG row, My files is in eActivity | `home.c`, `catalog.c`, `database.c` |
| Question on HOME, off until chosen | on until switched off | `settings.c` |
| Question's icons (`xq_icons`) | our pictures, one for each type | `logos.c` |
| The grey "TOOLS: Working" row | no row. `TOOLS` still opens on Show Working | `calc.c`, `solver.c` |
| CATALOG search: words centred in the title | "Search:" with a line to type on | `catalog.c` |
| Long messages in popups | they wrap, the box grows, then it scrolls | `popup.c` |
| Memory opens on Main Memory | on Storage Memory, our file explorer; Main Memory is the other tab | `explorer.c`, `memory.c` |
| A cable opens the connection box from any screen | only in Link and in My Files > Add files | `usblink.c`, `keywait.c` |

## Things to decide

1. **The Exam Mode record.** The lock and the power-on hook read the OS's own record of Exam Mode (`cgos/src/exam.h`), so
   that they do nothing during an exam. They only read it. `main` took its Exam Mode check out, and `noexamtest` guards that.
   The test passes, but this is a new use. If you don't want it, the lock has to ask in Exam Mode too, or come out.
2. **The cable.** `cg100-remote`, and the installer's update by cable, reach CG100+ only when it started with the cable in,
   or after Link was opened. In return the processor can sleep between keys with a cable in.
3. **Size.** This is one large pull request, against the "small and about one thing" rule. The parts share HOME, System and
   the popups, so they were merged together. The commits are split by part, and it can become several pull requests.
4. **CI** builds `CGOS.g3a` and the simulator only. `EACT.g3a` needs `./build.sh eactivity`, which CI does not run yet.

## Changes in `lib/` (shared with cg100-sdk)

These need the same change in cg100-sdk, or a decision not to. They were not made there.

| File | Change |
|---|---|
| `cg.h`, `files.c` | file names up to 40 characters; before, 15 |
| `cg.h`, `remote.c` | whether a cable is in, the OS's connection box, and its USB Flash and OS Update rows (`cg_usb_*`) |
| `power.c`, `power.h` | notes the OS left about a cable are cleared before an off, so the calculator doesn't turn on again at once |
| `cgos/hook/offhook.c` | not `lib/`, but it runs inside the OS: Start in CG100+ after an off in a Casio app |

`cgos/sim/cg.h` also gets the line for `cg_remote_busy()`. Without it the simulator does not build with clang on macOS.

## Sizes

Both built on the same Mac with the same toolchain.

| | bytes |
|---|---|
| `CGOS.g3a`, here (Python 1.29 is about 446,000 of it) | 3,080,108 |
| `EACT.g3a`, new | 2,343,960 |
| the limit | 3,145,728 |

## What was tested

Everything ran in the PC simulator on a Mac, with a genuine OS 02.20 image (its checksum is the one `tools/get-os-image.py` has).

**With the + off**: 477 key sequences here and on `main` at 9522766b, with Country on United Kingdom, International and Portugal, and through System. 451 end on the same screen, pixel for pixel. The other 26 are the Exam Mode page, where the message has other words. The United States was compared on the merge before (48e684ec), where only that page differed too.

**The suites**, all 178 of them:

| | suites |
|---|---|
| passed in full | 120 |
| passed in part | 34 |
| could not start | 24 |

These come from one full run on 23 Dec 2026. Suites that lost checks in it were fixed and run again, and the ones that can use the
OS images ran again with them. The whole set was not run again after those last test fixes.

- **Could not start, no private frames of the real OS (`ref/scrape`), 20**: simtest, calctest, catalogtest, settingstest, stattest,
  disttest, eqtest, gttest2, numineqtest, recurtest, mattest, ez1test, v101conictest, v101geomtest, v101probsimtest,
  v101pythontest, v101sheettest, v1dynatest, v1fintest, v1g3dtest. **Please run these.** They are the best check that Casio's own
  screens didn't change.
- **Could not start, other files**: boot2test (a file it reads isn't here), gint1test and v110colourtest (your toolchain folders),
  nov3fix1test (your key list).
- **In part, no emulator set-up**: v101boottest 0/15, v101darktest 0/16, v110idletest 0/54, v200boottest 0/0, v103powertest 19/43,
  v101settest 56/114, v200snaptest 26/52, onbtest 178/182, v101crashtest 39/54.
- **In part, no giac build or installer**: giac1test 0/1, v1giactest 6/33, v101mergetest 239/453, v1insttest 0/1, v101insttest 2/4.
- **In part, other files or macOS**: bat2test 124/128, clk1test 81/82, pwr1test 40/42, v1hwtest 19/51, v1hookstest 57/59,
  v1pwrtest 36/46, v101tlbtest 20/46, v1mergetest 11/14, v1smalltest 42/43.
- **In part, no instruction counts on macOS**: ez2test 28/29, v110searchtest 366/368, v110slidertest 89/90, v1graphtest 58/61.
- **Checks that fail, with the same score on `main` on this Mac**: cqtest 396/398, evaltest 20068/20077, stattest2 125/150,
  v1apps3test 139/141, v101worktest 272/273, theme2test 374/430. v110mergetest fails one check on both.
- **Worse here**: v101mergetest passes two checks fewer than on `main` (239 and 241 of 453). It counts the lowered baselines below.

New suites: `eacttest` 331, `anytest` 84 (answers checked with SymPy or bisection), `bigtest` 11213, `linktest` 52,
`locktest` 154, `cntrytest` 12, `theme3test` 144, `memfilestest` 258. All pass.

**`baseline.txt` goes down for nine suites**, against its rule. Each passes in full; it has fewer checks because the screen
it looked at is gone or drawn differently: v110polishtest 1334 to 1325, v103themetest 123 to 118, v101indextest 549 to 545,
v110filestest 42 to 39, v1dbtest 269 to 267, v110merge2test 56 to 54, and femboytest, opt1test and v110learntest by one.
It goes up for six: themetest, v1imptest, v1solvetest, v1solve2test, ux8test and v110audituitest. Many suites were changed to go through our menus, and frames of changed screens were recorded again after
looking at them next to the old ones.

## With v200snap and v200country

- Country is the engine from `main`, as a row of our System. International on OS 02.00 has another order than on 02.20
  (screenshots of an fx-CG100 on 02.00): both are there (`country_os200`).
- **Off and on with a password**: the screen kept for a start at ON (`keepscr.c`) is not stored when there is a password, and
  the lock screen is the first picture at ON. Typing the password no longer leaves SHIFT on in the app.
- `lib/remote.c`: a look at the cable that waits for quiet keys is put off by a second, so that the key waits can sleep.

## Not tested, or known gaps

- **A real calculator**: nothing in this version.
  Please look first at: the password at power-on with a dark theme, Link and sleep with a real cable,
  USB Flash and OS Update from Link (`cg_usb_mode()` has never run on one), and eActivity's saves on real storage.
- **Speed**: `costtest` needs instruction counts that macOS doesn't give, so it was not run. Any and long whole numbers can
  take a while; `AC` stops them.
- **The emulator suites**: starting at power-on, idle and power-off were not run in the emulator.
- **A popup glitch** seen earlier (a box drawn over an old one): the code was changed, but the glitch was
  never reproduced in the simulator, so whether it is gone is not known.
- **Languages**: our own settings, and eActivity's own words, are in English in every language.
- **OS 02.00**: the simulator can only pretend to be it. Backlight Level is left out of System there.
- **The password** asks before CG100+ opens. It does not encrypt files.
