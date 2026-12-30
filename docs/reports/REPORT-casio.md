# casio: eActivity, a password, and more maths

## In short

- **eActivity**: a new add-in (`EACT.g3a` with its part `CGEACT.CGP`) for pages with text, calculations, live graphs, pictures and strips that open other apps.
- **A password** for CG100+, asked at the start and after `ON`, with a recovery code.
- **Simultaneous (Curves)**: 2 to 6 equations of any kind, and every solution (the first ten when there is no end of them).
- **Question** in categories, with a picture for every type, and `TOOLS` and `SETTINGS` while typing.
- **Prime Factorization in FORMAT** with the + on, for long whole numbers too.
- **Science** on HOME: Biology, Chemistry and Physics from `main`, in one app. It lists the ones that are ticked, or all three while
  none is, so a skipped tour doesn't hide it. **Periodic Table** is an app of its own.
- **Screen Receiver** in Link: Casio's own program, a faster one of ours, or the PC's screen on the calculator.
- **Apps this calculator can't run** (Exam Mode, E-CON5 on some models) are greyed out on HOME.
- **Long file names** in Memory scroll while their row is lit.
- **The LGBTQ+ themes** have flat flag stripes in place of the gradients. Nonbinary is all four colours of its flag.
- **Everything on `main` up to e7bb2b43 is kept**: the parts, Notes, the CAS app as Calculate's screen, live documents, Link, Screen Receiver, the languages,
  MicroPython 1.29, Memory, Geometry, Financial, the self-test. A few screens look different or sit somewhere else. The table
  below lists each one.
- **This merged version has not run on a real calculator.** It was checked in the PC simulator, and in part in an emulator with Casio's OS.

How to use each part, with pictures: [docs/casio](../casio/README.md).

## What this replaces

These are choices, not fixes, and each is separate. If you prefer the screen on `main`, say which and it can go back.

| On `main` | Here | Where |
|---|---|---|
| System > User Name | Password/Username, on the same row; the rest of System is as on `main` | `sysapp.c`, `lockui.c` |
| Database on HOME | gone from HOME with the + on. Periodic Table is an app, Biology, Chemistry and Physics are in Science, the constants are in CATALOG > Sci Constants, Formulae is a CATALOG row, My files is in eActivity | `home.c`, `catalog.c`, `database.c` |
| Question on HOME, off until chosen | on until switched off | `settings.c` |
| Question's list and small pictures | categories, and larger pictures, one for each type (in `CGMATHS.CGP`) | `question.c`, `logos.c`, `logos_q.c` |
| Prime Factorization in TOOLS | in FORMAT with the + on; in TOOLS as the OS has it with the + off, and in the CAS app | `calc.c` |
| The grey "TOOLS: Working" row | no row. `TOOLS` still opens on Show Working | `calc.c`, `solver.c` |
| CATALOG search: words centred in the title | "Search:" with a line to type on | `catalog.c` |
| Long messages in popups | they wrap, the box grows, then it scrolls | `popup.c` |
| The LGBTQ+ themes' gradients | flat stripes in each flag's colours | `theme.c` |

## Things to decide

1. **The Exam Mode record.** The lock and the power-on hook read the OS's own record of Exam Mode (`cgos/src/exam.h`), so
   that they do nothing during an exam. They only read it. `main` took its Exam Mode check out, and `noexamtest` guards that.
   The test passes, but this is a new use. If you don't want it, the lock has to ask in Exam Mode too, or come out.
2. **Size.** This is one large pull request, against the "small and about one thing" rule. The parts share HOME, System and
   the popups, so they were merged together. The commits are split by part, and it can become several pull requests.
3. **The core is nearly full**: 4,500 bytes are left under its 2 MiB, against about 55,000 on `main`. The password, HOME and
   the popups have to be in the core; more could go into a part.
4. **CI** builds `CGOS.g3a` and the simulator only. `EACT.g3a` needs `./build.sh eactivity`, which CI does not run yet.

## Changes outside `cgos/src`

| File | Change |
|---|---|
| `lib/files.c` | one line; cg100-sdk needs the same |
| `lib/scrusb.c`, `lib/scrproto.c`, `lib/scrfast.c`, `lib/cable.c`, `lib/remote.c`, `lib/usbflash.c` | Screen Receiver; cg100-sdk needs the same |
| `cgos/hook/offhook.c` | it runs inside the OS: Start in CG100+ after an off in a Casio app, and nothing of it in Exam Mode |
| `cgos/sim/` | what eActivity needs to run in the simulator, and a build with clang on macOS |
| `cgos/CMakeLists.txt`, `eactivity/CMakeLists.txt` | the solver of Simultaneous (Curves), `cas_any.c`, is in `CGMATHS.CGP`, not in the core |
| `tools/build-giac.sh` | builds on macOS |

## Sizes

Built on a Mac with the same compiler version as the toolchain's. The giac part is the light build of khicas-cg100's `v1giac`,
linked with a `libsupc++.a` from GCC 14.1 (the compiler is 16.2), so please build that part again with your own toolchain.

| | bytes | the limit |
|---|---|---|
| `CGOS.g3a`, here (`main`: 2,041,708) | 2,092,652 | 2,097,152 |
| the core and its parts, without giac and the languages (`main`: 4,673,424) | 4,787,428 | |
| `EACT.g3a`, new | 1,810,404 | 2,097,152 |
| `CGEACT.CGP`, new, needed beside it | 2,455,200 | |

## What was tested

The tests were run on a Mac: the PC simulator with the images of OS 02.00 and 2.20, and part of it in an emulator that runs Casio's OS
with `CGOS.g3a` and its parts in storage. The numbers are in `cgos/tests/baseline.txt` and `public.txt`.

New suites, and two of `main`'s that got more checks:

| Suite | Checks | What it covers |
|---|---|---|
| `eacttest` | 394 | eActivity: pages, saves, a full or damaged file, `AC`, off and on |
| `locktest` | 154 | the password: right, wrong, recovery, Exam Mode |
| `anytest` | 152 | Simultaneous (Curves), its solutions and the angle units |
| `theme3test` | 144 | the flag themes |
| `questtopictest` | 140 | Question's categories |
| `ourstest` | 54 | what this version adds is still there after a merge; 49 of them without an image of OS 02.00 |
| `ouremutest` | 47 | apps, menus and settings in the emulator (it needs one, so it is not in `baseline.txt`) |
| `cntrytest` | 12 | the menus after a change of country |
| `v200kinbigtest` | 7927, was 7248 | long whole numbers |
| `memfilestest` | 273, was 262 | Memory's files and folders, long names |

Changed on purpose, so please look at these:

- **Baselines that went down**, because the screen they check is replaced here: `v1dbtest` 269 to 267, `v110filestest` 42 to 39,
  `v110merge2test` 56 to 54, `v200readingtest` 1209 to 1208, `v201homekeystest` 25 to 24 and `v110polishtest` 1919 to 1911.
- **Stored pictures that were made again**: two of `v110edexceltest`, the five of an app opening, and the records of `opt1test`.
- **Suites that press other keys here** because a row moved: the self-test's, `crithomefixtest`, `v200kinfixtest`, `v200screentest`
  and `v200qpicstest`.
- **The power-on hook** (`cgos/src/offhook_bin.c`) is built again from its source.

Faults found on the way and fixed: an `Execute` button and Question's list jumped where they should glide, Link called a
missing cable by a word from graph theory, and a switch-off in the CAS app opened HOME again in place of the app.

## Not tested, or known gaps

- **The CAS app without giac**: our build leaves `CGGIAC.CGP` out unless it is asked for (`CG_WITH_GIAC=1`). As on `main`, equations such as
  `x²=9`, numbers and Working then still work, and an expression with a letter, such as `2x+x`, answers "Needs giac: CGGIAC.CGP isn't here".
- **`v210castest`** needs a simulator with giac in it, which could not be built on this Mac, so its 1,350 checks were not run here.
- **A real calculator**: nothing in this version. Please look first at: the password at power-on with a dark theme, sleep with a
  real cable, and eActivity's saves on real storage.
- **Speed**: `costtest` needs instruction counts that macOS doesn't give, so it was not run. Simultaneous (Curves) and long whole numbers can
  take a while; `AC` stops them.
- **Switching off** was run in the emulator with `OFF` and `ON`. The off after a while without a key was not.
- **A popup glitch** seen earlier (a box drawn over an old one) was never reproduced in the simulator, so whether it is gone is not known.
- **Languages**: our words in CG100+ are translated; eActivity's own words, like the CAS app and documents, are in English in every language.
- **OS 02.00 and 2.20**: the simulator reads each one's own fonts and pictures from its image, but it doesn't run the OS itself.
- **The password** asks before CG100+ opens. It does not encrypt files.
