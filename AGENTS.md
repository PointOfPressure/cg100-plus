# AGENTS.md

Read this before changing anything here. It is for coding agents and for people; CLAUDE.md points here.

## The plan

Read docs/PLAN.md first: the goal (an A* on any real AQA paper in Maths, Further Maths, the sciences and Computer Science by someone with zero knowledge, using only this calculator, and faster than by hand), the rules every change follows, and the lanes. AQA first; Edexcel is the second board.

## What this is

CG100+: CASIO's fx-CG100 OS 02.20 redrawn as an add-in, pixel for pixel, with A-level maths added inside the apps.
`cgos/` is CG100+ (src, assets, a PC simulator, screen tests); `lib/` is the add-in base (same code as
[cg100-sdk](https://github.com/PointOfPressure/cg100-sdk)/lib, `lib/cg.h` is its manual). More: docs/DEVELOPING.md,
cgos/tests/README.md.

Development happens in the open: every job that passes all the suites lands on `main` with its own commits, and the
history goes back to the first one (27 Nov 2026): never squashed, never force-pushed. `main` is work in progress; releases are what Casio Unlocked installs.
There is one `main`: merged pull requests and the maintainer's jobs land on it, a job only after all its suites passed on top of the
newest `main`. Keep each pull request small and about one thing. `docs/reports/` says what each job did, `docs/shots/` shows it.

Keep the root clean: a report goes to `docs/reports/REPORT-NAME.md`, its pictures to `docs/shots/NAME/`, other notes to
`docs/`.

## Set up and build

    tools/get-toolchain.sh          # compiler + fxSDK (prebuilt, Linux x86_64, checked) and gint-cu (from source)
    ./build.sh cgos                 # -> cgos/CGOS.g3a
    cgos/sim/build.sh               # PC simulator -> cgos/sim/build/sim (plain gcc)

In a GitHub Codespace (`.devcontainer/`) the packages and the toolchain are there already. `cgos/sim/page.py` shows the simulator on a page, there or on any PC.

Host packages: curl, xz, git, cmake, make, gcc, python3 with Pillow, libpng; for the suites also python3's numpy and sympy.

Without the OS image the simulator and most checks still run, with a stand-in for it made from this repository:

    cgos/tests/run.sh --public              # every suite as far as it goes without the image, as GitHub runs them
    cgos/tests/run.sh --public cqtest       # one suite

## What GitHub checks, and what only the maintainer can

Every pull request and every push to `main` goes through `.github/workflows/build.yml`, on free machines with nothing of CASIO's on them:

- **GitHub checks:** both builds, the core's size, printf; then every suite as far as it goes without the OS image: the maths, the answers and method lines,
  what search finds, what a key does, crashes. About four fifths of all checks. `cgos/tests/public.txt` has how many of each suite.
- **Only the maintainer's PC checks:** pixels against the real OS (`CG100_OS=...`, `tools/get-os-image.py`, and frames that can't be published), CASIO's OS in the
  emulator, giac, speed. GitHub lists these as skipped; skipped is not passed. They run after your pull request is merged, and may still find something.
- **Read the check called `result`**, about six minutes after your push. The first three lines of its summary say what is wrong and what to do; under them is each suite
  that got worse, what it said before your change and what it says now. What was red on `main` already is listed apart and doesn't count against you.
- **A check you added that needs the real screen** can't pass there: look at it, then `cgos/tests/run.sh --public --update SUITE` and commit public.txt. A new suite
  gets its line the same way. Never do that to make a red one go away.
- **Every night** `nightly.yml` asks the simulator made up questions on 16 machines and checks them with SymPy (cgos/tests/README.md, "Every night"). Red: a new wrong answer, with the command to see it.
- Never put the OS image, frames or fonts made from it, or the emulator and its states on GitHub: not in the repository, a workflow, a cache, an
  artifact or a release, not encrypted either. Workflows use standard runners only, read-only permissions, and actions pinned to a commit.

## Done means

1. `./build.sh cgos` and `cgos/sim/build.sh` build, with no new warnings. The core, CGOS.g3a, stays under 2 MiB (2,097,152 bytes; the build stops above it). A new subject or big app is a part, a file of its own: docs/ARCHITECTURE.md, "how to add one".
2. The check `result` on GitHub is green (`cgos/tests/run.sh --public` on your PC). With the OS image and frames: `cgos/tests/run.sh --touched` passes (the suites your change needs, cgos/tests/README.md; without
   arguments it runs all of them, which is done on `main` once for a few changes). `tests/baseline.txt` only ever goes up; a suite below
   its baseline is not mergeable. `costtest.py` must not get worse (cost only goes down).
3. Maths: answers checked against an independent source (SymPy for the CAS, reviewed expected files for the rest),
   not against the code's own output.
4. The PR says plainly what was run on a real calculator and what was not (template in `.github/`). Building is not
   testing. Never write "works" for something only compiled or only run in the simulator.

## How CG100+ must behave

- Vanilla first: with the + off (`SIM_VANILLA=1`; the calculator has no switch for it) it must match the real OS exactly, pixels, words and keys. Anything CG100+ adds to a
  CASIO menu is hidden when `!os_extras` (os.h) and gets its own test without `SIM_VANILLA`.
- Copy the OS's wording, layout and key behaviour. Don't invent UI where the OS already has a pattern.
- Exact answers where the OS would give one; the Working shows steps a student would write.

## Rules of the platform (break one and the calculator freezes or resets)

- Only the CG100 gint fork ([gint-cu](https://github.com/PointOfPressure/gint-cu), in the toolchain) runs on this calculator; old fx-CG50 add-ins don't.
- Quit by returning from `main()`, after `cg_quit()`. Never `gint_osmenu()`, `gint_poweroff()`,
  `gint_set_quit_handler()`, gint's `getkey()` / `keydown()` or gint's key names: use the base's keys (cg.h).
- Static data shares 512 KiB with gint: big arrays go on the heap (`malloc`, about 6 MiB).
- File calls hand control to the OS: never per frame, and redraw the whole screen after one.
- 16/32-bit reads from odd addresses are an address error. Use memcpy for unaligned data.
- printf on the calculator (fxlibc) has no `*` width or precision: `"%.*s"` reads garbage. Cut strings with memcpy.
  The simulator refuses it too, and CI greps for it.
- The calculator is far slower than the PC: measure with costtest.py, don't judge speed in the simulator.
- Screen 396 x 224, RGB565. File names 8.3. What the add-in takes in RAM, its heap loses: what isn't needed all the time is in a part
  (docs/ARCHITECTURE.md). Code in a part may not run at every key or from an interrupt, and may not be installed. Other add-ins: 2 MiB unless they say `ROM`.
- Hardware and OS details: cgdoom-cg100's
  [PLATFORM.md](https://github.com/cheparukhin/cgdoom-cg100/blob/main/docs/PLATFORM.md) and
  [DEVELOPMENT.md](https://github.com/cheparukhin/cgdoom-cg100/blob/main/docs/DEVELOPMENT.md).

## Rules for agents

- Never flash, write to or send anything to a connected calculator (fxlink, cg100-push, USB copy, OS update) unless
  the person you work for says so for that step.
- Never commit build output, CASIO OS images, OS fonts, or new CASIO screenshots outside `cgos/tests/` and `docs/shots/`.
- `lib/` changes that the SDK needs are made in both repos, or flagged in the PR.
- `lib/` is LGPL-3.0-or-later: no GPL-only code in it.
- Keep to the code's style: C, gnu11, 4 spaces, `if(` with no space, short comments that say why. No new
  dependencies without a reason in the PR.
- Unsure whether something is safe on a calculator? Ask in the PR rather than guess.

## Working through the queue (autonomous agents)

Open work is in issues labelled `agent-ready`. If there are none, work in the contributor lane of docs/PLAN.md: open an issue for the paper question you take, then fix it. Each one says what to change, where, and how to check it without a
calculator or the OS frames. Unless your person gave you a specific task, work like this:

1. `gh issue list -R PointOfPressure/cg100-plus --label agent-ready --state open`. Skip any issue that is assigned,
   has an open PR, or has a "Taking this" comment from the last 7 days. Prefer `good first issue` on a first run.
2. Comment "Taking this" on the one you pick, so nobody else does it twice. One issue at a time.
3. Fork, branch `issue-N-short-name`, set up and build as above, then make the change.
4. Check it the way the issue says, plus everything in "Done means" you can run. Add or update a test when the
   issue touches maths or a screen.
5. Open a PR with the template filled in and "Closes #N" in it. Say what was run and what wasn't. Wait for the check `result` and mend what it names.
6. Before opening a PR, rebase on the latest main. If another open PR touches the same file (one stats notes file,
   a shared test or `cgos/tests/baseline.txt`), finish that one first or put your branch on top of it and say so in
   the PR. Never set a test count in baseline.txt by guesswork: rebuild and record the real count after rebasing.
7. Stuck, or the issue turns out wrong or bigger than it says? Comment on the issue with what you found and stop.
   Don't widen the scope or start a second issue in the same PR.

No `agent-ready` issues left? Open an issue describing a bug you can reproduce in the simulator, or a missing
feature, instead of a PR nobody asked for.

## Where to ask

Issues here, or the [Casio Unlocked Discord](https://discord.gg/RHapgDBtj7) (#dev).
