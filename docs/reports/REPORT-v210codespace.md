# v210codespace: CG100+ in a GitHub Codespace

Somebody who wants to help, on Windows say, can open the repository in a browser and build, try and test it with nothing to install.

![the simulator's page beside the code](../shots/v210codespace/page-wide.png)

In a narrow window: ![the page, narrow](../shots/v210codespace/page.png)

## What was missing

The build needs Linux. On Windows that meant setting up WSL first, and the simulator only wrote a picture file for keys given on a command line.

## What changed

| | |
|---|---|
| `.devcontainer/` | Ubuntu 24.04 pinned by its digest, the packages GitHub's own tests install, plus ccache. `tools/get-toolchain.sh` runs once, when the Codespace is made. An ordinary user, no secrets, only the C and Python extensions |
| Machine size | None is asked for, so GitHub offers its smallest (2 cores), which uses the free hours slowest. Asking for 4 would have ruled that one out: the setting is a minimum, there is no maximum |
| `cgos/sim/page.py` | A page with the simulator's screen and the calculator's keys, with python3 alone. It builds the simulator if there is none, listens to the machine itself only, and the Codespace's link to it is private |
| README, docs/DEVELOPING.md, AGENTS.md | "Open in Codespaces": what to type first, how to test, how to get the files onto a calculator (all of one build, as one zip), whose the free hours are |
| `cgos/tests/groups.txt` | A change in `.devcontainer/` asks for none of the slow suites |

**How the page works, and why so.** The simulator takes keys and draws the last screen, then ends. Two ways to make a page of that:

1. Keep one simulator running and send it keys. That needs a second way of waiting for keys in `sim.c`, and a running program to look after.
2. Run it again from HOME with all the keys at every press. This is what it does: `sim.c` is unchanged, a press takes 20 to 100 ms (0.2 s after 500 keys), and
   after an edit "Run again" shows the same keys in the new code. The keys under the screen can be pasted into a report or a test.

The cost of 2: nothing is kept between presses but the keys, and there are no animations.

**The stand-in.** Without CASIO's OS image the page says above the screen that some letters and pictures look different from the calculator. A few signs are small
boxes, the ×10 of a number like 5.46×10⁻³ among them.

## How it was checked

- **In Docker**, from this image, limited to 2 cores and 8 GB, as the ordinary user, in a fresh clone with an empty home. The PC was busy with other work:

  | Step | Time |
  |---|---|
  | `tools/get-toolchain.sh` | 14 s |
  | `./build.sh cgos`, the first time | 4 min 7 s |
  | `cgos/sim/page.py`, with the simulator's first build | 2 min 36 s |
  | `cgos/tests/run.sh --public cqtest` | passes, 398 checks; the run also had a second script in it and took 4 min 33 s |

- **With the Dev Containers command line** (the open tool for this file format): `devcontainer up` on a fresh clone reads the settings, builds the machine, runs the
  toolchain step and ends with "success", user `vscode`. In it the simulator builds and the new suite passes, 42 of 42.
- **The page in Chromium**: buttons, typed keys, Undo, Start again, a key that doesn't exist, a reload.
- **New suite** `v210codespacetest`, 42 checks: the machine's settings, every key of the simulator on the page once, eight screens the same pixel for pixel as the
  simulator's, wrong input, a missing image, a simulator that crashes, and the commands in the texts.

## Not checked

- **A real Codespace.** Nothing was pushed, so GitHub hasn't made one yet. To look at after the merge: that it is made without an error, that the page opens beside the
  code, that its port is listed as private, and that the zip downloads.
- Nothing here needs a calculator, and the add-in itself is unchanged.
