# REPORT v200tear: no more half-drawn pictures while a list scrolls (CG100+ 2.0.0)

**In short, for Sayer.** The tearing had one cause, everywhere: pictures were sent to the screen at any moment, also while the screen was half-way through
showing the last one. Now each one waits until the two can't meet. In an emulator with a screen that is refreshed like a real one:

| 60 Hz screen, keys held or tapped | torn pictures shown before | now |
|---|---:|---:|
| Storage Memory, DOWN held | 56 of 167 | 0 |
| My files, DOWN held | 32 of 93 | 0 |
| Solve a Question's list | 139 of 267 | 0 |
| Catalog | 69 of 164 | 0 |
| A Statistics table | 51 of 177 | 0 |
| HOME, RIGHT held | 11 of 125 | 0 |
| 3D Graph turning, OLED and Full Screen | 15 of 71 | 0 |
| Opening and closing apps and menus | 73 of 105 | 0 |

(Light with animations unless it says so. The other looks and lists are below.)

- **Not run on a real calculator.** The fix needs the real screen to answer one question, "which line are you on?". If it does, tearing should go. If it does not, CG100+
  notices, waits for nothing, and only the animations tear less than before.
- **To see which it is: the add-in Tear** (`./build.sh tear`, `tear/Tear.g3a`). Its first page says "Says its line: yes" or "no". RIGHT shows moving bars, RIGHT again a
  moving list; OK switches between *in step* and *not in step*. There is no setting in CG100+.
- **Speed:** a held key moves at the same pace or a little faster. Without animations a key's picture is there up to 3 ms later.
- **A lost key, found on the way and fixed:** now and then a second press of the same key did nothing. More below.
- **Power:** the processor is awake about a quarter less during animations.

![Before: six torn pictures](../shots/v200tear/before.png)

*Before: six pictures the emulated screen showed. Rows cut in half, a menu half gone.*

![After: the same screens](../shots/v200tear/after.png)

*After: the same places. In My files, Question and the table the selector or the list is on its way to the next row, which is the animation.*

## A better path

- **The screen's own "now" signal.** Casio's OS switches on the screen's tearing-effect signal at every start and never uses it. If that wire goes to the processor, a
  picture could start by itself, without asking. Nothing in the OS tells where the wire goes; finding out needs a real calculator, and only pays if the question above gets no
  answer.

## What was wrong

1. **The pages were right.** The first suspicion was wrong rows in the lists. 96 runs (12 lists, tables and texts; Light, OLED with Full Screen, Light with Large Text, Dark
   with both; animations on and off) end on exactly the page that single keys reach, and without animations every picture on the way is such a page. That was already so
   in the build before this job. Nothing in `explorer.c` or `cudb.c` had to change.
2. **The moment was wrong.** The screen shows its memory from the top down, about 60 times a second. A picture written meanwhile overtakes it or is overtaken: the top shows one
   picture, the rest the other. Nothing in lib, CG100+ or Casio's OS waits for anything.
3. **Animations made it worse.** A step was up to a dozen boxes, sent one by one, and there was a step every 8 ms, twice as many as the screen can show.

## What the screen offers

Read from the OS's own code and from what it sends at start-up (02.20, in the emulator):

- It is a MIPI DCS panel. The OS sends 0x35 00 and 0x44 00 00 (tearing-effect signal on, at line 0) and 0x36 00 (rows from the top down, the way we write too) at start-up and
  when it wakes. Nowhere else, and it never asks for the line (0x45).
- The refresh rate, the blank lines and the time to send a picture are in no public data sheet. Nothing depends on a guess: they are measured at the first start.

## What changed

- **One place: `lib/panel.c`** (new). `dupdate()`, `cg_update_rect()` and everything CG100+ sends go through it. It asks the panel for its line, and begins when
  the refresh can't meet the picture: all of it is new in this refresh, or all of it in the next.
- **It checks the answer first**, once, in the first quiet moment after the start, by watching two refreshes. The line must count up evenly and start again every 10 to 25 ms.
  An answer that is always 0, stuck or noise is not used.
- **An animation's step is one picture** (`theme.c`, `menuanim.c`): put together in memory and sent in one go, one a refresh. That takes 177 KB while animations are on.
  Without that memory it works as before.

Weighed and not taken: the tearing-effect signal (wire unknown); waiting for the start of every refresh (8 ms a key on average, this is 1 to 3); a fixed pace without
asking (it can't know where the refresh is, so it only moves the tear).

## A key that was lost

The last test run found it, on OS 02.00: of five OK presses in the welcome tour one did nothing, at half of the paces tried. The fault is older than this job. A key wait
reads the keyboard, then sleeps. A key let go in the instant between the two was seen by neither, so the same key pressed again looked as if it was still held. An
animation now ends just when a normal tap does, which made it happen far more often in the emulator (10 of 100 presses, none of 100 before).

Fixed in `lib/keys.c`: no key was down as the sleep began, so one that is down after it is a new press. After it 0 of 200 presses are lost. `gint1test.py` has the case; the old
code fails it.

## How it was checked

**Torn pictures**, 60 Hz, two runs each, shown changed / torn before, and torn now:

| | Light | OLED, Full Screen | Light, no animations | now |
|---|---:|---:|---:|---:|
| Storage Memory, DOWN | 167 / 56 | 90 / 15 | 75 / 7 | 0 |
| Storage Memory, UP | 161 / 57 | 86 / 13 | 73 / 7 | 0 |
| My files | 93 / 32 | 53 / 11 | 30 / 0 | 0 |
| Settings | 75 / 10 | 45 / 7 | 33 / 3 | 0 |
| Catalog | 164 / 69 | 145 / 38 | 54 / 2 | 0 |
| Question | 267 / 139 | 172 / 36 | 111 / 11 | 0 |
| HOME, RIGHT | 125 / 11 | 79 / 7 | 48 / 6 | 0 |
| HOME, DOWN | 46 / 13 | 29 / 7 | 14 / 4 | 0 |
| Table | 177 / 51 | 101 / 18 | 77 / 13 | 0 |
| 3D turning | 73 / 3 | 71 / 15 | 94 / 22 | 0 |
| Pages (PAGE DOWN) | 47 / 15 | 35 / 3 | 38 / 6 | 0 |
| Files, tapped | 90 / 36 | 93 / 40 | 20 / 0 | 0 |
| HOME, tapped | 111 / 23 | 110 / 19 | 18 / 4 | 0 |
| Opening and closing | 105 / 73 | 110 / 67 | 26 / 9 | 0 |

- **Other screens:** 50 Hz, 70 Hz, a slow and a quick bus: 0 torn everywhere.
- **Screens that don't tell their line** (three kinds): CG100+ asks no more, and keeps its pace. With animations fewer torn than before (Question 129 to 59, Storage Memory
  56 to 44, opening and closing 66 to 36), without animations the same as before.

**Speed**, the same emulator, before and after:

- Frames in 2.6 s of a held key, two runs: Storage Memory 200 and 198 in Light, 180 and 196 in OLED; HOME 98 and 98; 3D turning 140 and 140 in Light, 112 and 116 in OLED,
  144 and 140 without animations.
- A key to its last picture: Storage Memory 82 to 76 ms, My files 74 to 68, Settings 84 to 85, Question 83 to 87, HOME 162 to 166, TOOLS 121 to 117. Without animations:
  Storage Memory 25.4 to 27.9, HOME 11.3 to 14.0, Catalog 3.9 to 4.3.
- An app that opens shows its first step 12 to 17 ms later in animations: it was shown in pieces before.
- `perfbench.py`: 862 of 862 screens the same, the same work. `costtest.py`: the same 21 keys over its old baseline as main.

**Power** (`v200powertest.py`), a second of a menu sliding in: awake 196 to 147 ms; HOME's selector gliding: 135 to 96 ms. The selector sends more pixels than it did (whole
rows, by DMA while the processor sleeps) and the menu has a few more wake-ups. A waiting screen costs what it did.

**Size:** the core is 2.7 KB larger, and well under its limit of 2,097,152 bytes. No new compiler warnings.

**New suite: `v200teartest.py`**, 235 checks, 3 minutes: the torn count on five screens, three that don't answer, the pace, the 96 page runs. It needs the emulator, so GitHub skips it.

**Changed in other suites, because an animation has one step a refresh now, not two:** `v200animtest.py` asks for 3 steps a row at 50 ms, was 4; for 5 steps in the short list, was 8;
and lets the first step of a selector's change of shape come further. `v200powertest.py` has the new costs of the two animations. HwBig's pictures in `v1hwtest.py` were taken again: one address
in them is 32 bytes further.

## Not covered

- **The pictures of switching off and on** are sent from an interrupt that can't wait, and the crash screen on purpose doesn't. They can still tear.
- **Casio's own screens** are Casio's.

## What only a real calculator tells

In DEVICE-TODO.md, one line each: whether the panel says its line, its refresh rate and the time a picture takes, whether the tearing is gone in Storage Memory, My files, 3D Graph and
menus, and whether the first start is still clean.

## For the other repositories

- **casio-cg50**, branch `v200tear` (from v110colour): the emulator's screen can be scanned (`emu_go/panelscan.go`), and logs what it is sent (`paneltrace.go`). Off unless asked for. The
  suite needs that branch.
- **cg100-sdk**: `lib/panel.c` (new), `lib/cg.h`, `lib/sys.c` and `lib/keys.c` (the lost key) are to be copied there. An add-in that uses `dupdate()` gets it without a change.

Inbox: there were no notes.
