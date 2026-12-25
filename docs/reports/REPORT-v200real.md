# v200real: why 2.0.0 stopped on the real calculator (CG100+ 2.0.0)

## For Sayer, in short

- **The freeze (24 Dec, 14:50): very probably the USB cable.** With a computer on the cable, CG100+ could hang for good in the middle of
  anything, 3D Graph included. It happens when the computer sends its first question a second time, a few millionths of a second after the
  first. Reproduced in the emulator, and fixed. What I can't prove is that this was *your* freeze: it left no record. If the cable was not in,
  it was something else.
- **The "fatal system error" (about 14:48): not explained.** Nothing I ran shows it. I found one real fault that could cause it, in the loader
  (C), and fixed it on a branch. That is a candidate, not an answer.
- **"Memory ERROR" in Python: explained and fixed.** After a while in several apps most of the memory was held by parts of CG100+ nobody used
  any more. Python then said Memory ERROR, and 3D Graph and Spreadsheet did not open.
- **Another crash found on the way, and fixed: Graph&Table.** Delete a function, then open View Window (or Equation > Solver > Tools > Recall): CG100+
  could stop with its own error screen. View Window has had it since 23 December, so your build has it.
- **If it freezes again, it now says so.** After 20 seconds: "CG100+ is not answering / AC: leave CG100+". AC takes you out, and the next start
  keeps a record: the app, what 3D Graph was doing, the kinds of the last keys (never what you typed), the memory.
- **Not one line of this has run on a real calculator.** Everything is from the simulator and from Casio's OS in an emulator.

**Before the next build goes on a calculator:** the USB fix is in gint, on its branch `v200real`, and the loader's fix on a branch too. The job v200gint
merges both right after this one. Until `GINT_COMMIT` in tools/get-toolchain.sh is raised and the toolchain is made again, a build has only the message and AC.

**What to try:** Link > When plugged in > Remote, then 3D Graph for ten minutes with the cable in, then without, going to HOME and other apps in between. The short list is in DEVICE-TODO.

![the message, and after AC](../shots/v200real/not-answering.png)

The same three apps with little memory left, before and after:

![before](../shots/v200real/short-of-memory-before.png)

![after](../shots/v200real/short-of-memory-after.png)

### A mistake of mine that touched other lanes

My copy of the toolchain still pointed into the machine's shared one. So from about 15:37 to 19:03 on 24 Dec my unfinished gint was installed in the
shared toolchain, and calculator builds made then have it inside. The file says so: `strings CGOS.g3a | grep cu-` gives `cu-32e7a3e-dirty`,
`cu-ca0a431` or `cu-954c280`; the right one is `cu-32e7a3e`. The shared toolchain is back as it was, compared file by file. Main's folder and batch have built again since. At 21:36 only the folders of four lanes that have landed still had it: fastrun, fastrun2, v200smooth and v200power. **What emulator suites said about a build of those hours has to be run again**
before a release; a build in one of those four folders starts from nothing by itself. The build on Sayer's calculator (13:31) is not one of them.

### A better path

The link opened by itself and was closed again for every storage call. That is why a cable alone put CG100+ on and off the bus all day. v200cable has ended that
since: `lib/cable.c` alone owns the cable, and CG100+'s own link is off until someone chooses HOME > Link > When plugged in > Remote. So with the settings as they
come, the freeze of B can no longer start. With Remote on, it needs gint's fix as well.

## What was wrong

| | what was wrong | what changed | how it was checked |
|---|---|---|---|
| A Memory | a part stays in memory after its app was left. Only opening another part gave it back, an ordinary request did not | a request that would fail closes the parts nothing runs in, and asks again (src/memroom.c) | the emulator with 50 KB left in one piece: the build of 24 Dec fails in Python, 3D Graph twice and Spreadsheet, this one shows the same screens as with plenty. Also with every idle part closed at every request |
| B USB, the freeze | a second SETUP while the first is being answered: the interrupt waited for a state that could not come any more, with everything else shut out | gint: a new SETUP drops the answer before it, nothing in the interrupt waits without an end, answers are no longer than asked for | a computer in the emulator that repeats each SETUP after 6, 20 and 45 µs: before, frozen for good; now it is answered, and so are the keys |
| B USB, on and off the bus | the link was closed with the calculator still on the bus: the computer saw a device that did not answer, for minutes | closing takes it off the bus first (now in v200cable's lib/cable.c, and in gint) | the computer's log: one reconnection, no errors |
| C Loader | before each start the processor's data cache is dropped without being written back: 30 lines that Casio's OS had just written, among them its file tables and timers. So says the processor's manual; calculators have run this since 1.0 | everything is written back first | the emulator's cache model: 30 lines lost before, none after; the loader's own 8 checks |
| D Graph&Table | a deleted function's row still pointed at its line, whose memory was given back. View Window (looking for a sine) and Solver's Recall look at all 16 rows | the row is emptied, wherever the list gets shorter; View Window looks at the rows in use | found by random keys; the memory-checked simulator reports it before and not after; two checks in v200crashtest |
| E Code in the cache | gint copies its interrupt code and did not write it back before running it; by the manual the first interrupt could run old memory | written back (gint) | the cache model stops the released gint there, not the new one |

C and E need the real processor to behave as its manual says. That it has not crashed at every start says it is kinder, or that the lines leave the cache
in time by luck.

## If it happens again

- **src/stall.c**: a timer of its own looks every 2 s whether a key was looked at or some work said on the screen that it goes on. A waiting screen costs no
  wake-up for it: a key wait puts the look off before it sleeps (v200powertest found that my first version woke the calculator every 2 s). Its interrupt is
  above the USB module's, so it also gets out of a hang there. It can't help inside Casio's OS or with all interrupts off. giac has its own AC.
- **CG100P.LOG**: a "freeze" record, and in every record the last 12 keys' kinds, the stage of 3D Graph, the memory area by area, the open parts, the last
  request that got nothing, and calls in the parts too. A missing folder is no error any more.
- With the released gint the address and the kind of a crash can be wrong in the record: showing the crash screen can overwrite them. PC, PR and the calls are right. Fixed in gint's branch.
- **The free memory without an error**: `cg100-remote LOG` now begins with the memory areas and says at each app how much is free.

## What was run

- **v200realtest** (new, 45 checks, a minute): memory that runs short, a loop that never ends in 3D Graph and in the USB interrupt, no false alarm in 100 s
  without a key (dimmed in between), a minute off and a long Python loop, a computer on the cable. With the released gint its cable part expects the message and AC, with
  the fixed one the answers.
- Long random runs with the settings of Sayer's calculator. Leaving and coming back: 40 runs, about 45,000 keys, 3D Graph and other apps, out to Casio's
  HOME and its own 3D Graph and in again, half of them with a computer on the cable: no crash, no freeze. Staying inside: 20 runs of 50 to 80 rounds, an app and random
  keys each; one of them found D. Then 40 runs of 40 rounds with all freed memory overwritten, on the fixed build: no crash, no broken memory, no new record,
  no false "not answering".
- v101crashtest 54, v200crashtest 69, v110idletest 54, v200snaptest 52, v200usbtest 32, v200g3dtest 203, partstest 183, partscachetest 53, v200powertest 139, v200timetest 90: all pass.
- The emulator learnt what it lacked: the data and instruction cache with write-back and one memory under two addresses, two TLB entries for one address,
  misaligned access, RAM of the OS that we write to, freed memory filled with a pattern, and a computer on the cable. It is a test mode (branch below).
- **Not found, though looked for:** writes of ours into the OS's memory, two TLB entries for one address, misaligned access.
- **Not done:** DMA that takes time, in the emulator.

- **Size:** the core is 4,004 bytes larger than main's for the watchdog, the records and giving memory back. `sizetest` allows it.

## Inbox notes acted on

Python's Memory ERROR (cause, fix, message); records with the size asked for and the largest free piece; the "-3" records; the free memory in a line Sayer can read;
the OS image and loader of 1.0.x, with CUHOOKS.BIN and CUSTART.BIN. The idea that the OS's stack area was full does not hold: this model's gint has no such
area (`_ostk`), and all requests go to one of 4 MB. "op 1 took 1.2 s and 2.1 s" is Casio's own flash writing.

## For other lanes

- **v200cable**: the USB faults and fixes are in gint's docs/cu.md, section V200REAL. Left: an unknown request is not refused (STALL), so the computer waits 5 s for it.
- **SDK**: lib/cg.h, lib/keys.c (`cg_key_looks`) and lib/sys.c (`cg_idle_hook`) changed.
- **v200smooth**: its `part_malloc` asks the parts for room where the symbolic maths and the line drawer need it. Now every request does; both stay, neither harms the other.
- **v200g3dbox** landed first; merged as its report asks: its code, with this job's line for the error log in `no_room()`.
- **v200gint**: v200realtest looks at what is in the build. With the new gint in it, its cable part expects answers instead of the message, and has to pass as well (it did, 45 of 45).
- **v200direct**: the loader's fix is one function, `cache_invalidate_all`.

## Branches

All named `v200real`, none merged or pushed: this one; gint-cu (954c280); the emulator, casio-cg100 (8d8ba3c), which v200realtest needs; cu-loader (2aee3c2, from bf7f76a).
