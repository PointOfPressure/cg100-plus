# v200selftest: the calculator tests itself

**System > Version > TOOLS > Self-test** (search: SELF TEST, FAULTY, BROKEN, DIAGNOSTICS). CG100+ presses its own keys through 99 short jobs in every app and
part and compares 261 screens with what the same source draws in the simulator. About 1 min 40 s. AC, held, stops it. The result says how many screens are
as expected, names the others, keeps a picture of each (up to ten) in Database > My files, and says which build and OS this is.

## A better path
Not needed for 2.0.0, but cheap from here: the installer could offer "Run the self-test" after an update by leaving a small file that CG100+ looks for at its start. Then ten testers
need no instructions at all. It needs a line in the installer and about 20 lines in `strun.c`.

## What it found while it was made
1. **OS 02.00 (model 875): 288 of the Catalog's 482 names were wrong.** CG100+ reads Casio's names out of the OS. They lie in three blocks; for 02.00 only the start of one was
   converted (`osfont.c`, `os_rom`). HOME's search had no "sum" and no "modulus" there, Pol( and Rec( had no name, and a name picked was typed as whatever bytes were there. Now all
   482 read the same as on 02.20, checked byte for byte against a 02.00 image (private) and by the self-test on 02.00 in the emulator. Python's list of Casio's own words is still not found on 02.00
   (it was not before either; the list is not shown): not mended here.
2. **The crash screen was written over.** After 20 s it got "CG100+ is not answering" across it and the log a second record, a "freeze" that never was. `elog.c` tells the watchdog that
   it is waiting (`STALL_ALIVE`).
3. **Python keeps memory.** About 3221 KB are free before each check. After a script and back at HOME, Python still holds about 1.2 MB (2064 KB free; 2022 KB after typing). Theme keeps about 175 KB, a polar curve 127 KB, Geometry 87 KB. Not mended: it is a finding for whoever does Python next.
4. **With the storage full, the message at a start crashed CG100+.** The result's "storage is full" box was drawn before its picture was unpacked. Now it is unpacked first (`main.c`); only the self-test shows a message that early.
5. **AC held during a start was lost** (`cg_init` waits for its release and forgets it), so AC sometimes did not stop a run. `cg_start_keys` remembers it.

## How it works, and the ways not taken
- **A fresh start for every check.** Start writes what is unsaved, leaves a mark in the RAM that a restart does not clear, and ends CG100+; the loader starts it again (0.4 s). A start that
  finds the mark does one check with a new CG100+'s settings, and ends too. A check that finds itself half done at a normal start was a crash: the result says "CG100+ ended here".
  - *Not taken: one long run in one session.* It would have to put every app's state back afterwards. One forgotten variable and somebody's work is gone; and one check's leftovers change the next one's screens.
  - *Not taken: a second add-in that sends keys.* It would test another program than the one people use, and could not see CG100+'s memory.
- **Nothing reaches storage.** During a check every file call of CG100+ is answered in memory (`cg_file_fake`, `lib/files.c`), its own parts are read. So there is nothing to put back after AC, a crash or an empty battery. What
  a run does write, at its end: CG100T.LOG, and the pictures of wrong screens. The next Start deletes the last run's pictures.
- **The clock, battery icon, cursor and animations** stand still in a check. The panel shows the self-test's own page meanwhile, not the screens rushing by.
- **What each screen should be** is worked out at every build (`tools/selftest-sums.py`: builds the simulator, runs the checks for OS 02.20 and 02.00, 15 s; kept by content, so a second build costs nothing). A changed screen
  needs nothing done. Without the OS image (GitHub) there are no checksums, and Start says so.
- **An OS that is neither 02.20 nor 02.00**: Start says that it has nothing to compare with. It never guesses.
- **A part that isn't installed** is named as that, not as a fault. giac's file counts as not there: it is on few calculators.
- Refused: with a cable in (and a cable put in stops it), with low batteries.
- After a crash the run does not go on to the next check. It says where it ended; that is what matters, and a calculator that has just crashed should not be driven further.

**The rule for everything new.** Joins System > Version > TOOLS as its fifth row (OS Update, Licence, Supporters, Exact Maths), where one looks for what this CG100+ is. Replaces nothing: there was no such thing. One row
more there, one in search, found by its own words only: with "check" and "test" as its words it stood among the maths (TEST listed it over Binomial Hypothesis Test), so those are not its words. With the + off, or without its part, neither is there. 15 KB, a part of its own (CGTEST.CGP), 3 KB in the core.

## What was checked, and how
- **The real files on the emulated calculator** (`v200selftestemu.py`, 94 of 94, on this branch with main merged):
  - A good build: all 261 screens as expected on OS 02.20 (1 min 44 s) and on OS 02.00 (about 2 min 23 s).
  - A build with two deliberate faults: the changed word in Numeric Inequality is named, with its picture; the illegal instruction in Spreadsheet gives the crash screen, one record in CG100P.LOG, and "Spreadsheet: CG100+ ended here".
  - AC at 30 places of a run: stopped at all 30, and the result says so.
  - Storage with no room left (filled until nothing goes in; not tried: a few KB left): the run ends, its result is shown, it says that it was not kept, and no file of the user's or half a picture is touched or left.
  - The user's files are byte for byte the same after a good run, AC, a crash and the power taken away in the middle.
  - Physics' part deleted: "checks need a part that isn't installed", no fault named. giac's file there: nothing changes. A cable put in during a run stops it, and with one in, Start does not begin.
- **The simulator** (`v200selftest.py`, 417 of 417): every check runs twice with the same screens; each app and part is in at least one; the words that find it; not there with the + off or without its part.
- All 261 screens looked at, so that none of the checksums is of a wrong or empty screen.
- **Suites that know the parts** had to learn the new one: partstest (261), partsgiactest (177), latetest (2040), groupstest (85). latetest was right about one thing: a part must leave file calls to the core. The self-test's are in `strun.c` now.
  partstest also read 16 entries of a list that has 8, which worked until the linker put something else behind it.
- HwBig's four pictures (v1hwtest) are recorded again: the base has 16 and 32 bytes more static data, nothing else in them is different.
- The core is 1,939,012 bytes (limit 2,097,152).

**Not run on a real calculator.** Everything above is the simulator and Casio's OS in the emulator.

## For the installer (nothing changed there)
- `CG100T.LOG`: collect it as CG100P.LOG is. First line `CG100T.LOG 1`, then one record, `== date time selftest`. Up to the line `--` it is what the calculator shows; after it, a line for every check:
  `number name: result, as expected/compared, seconds, KB free before and after, errors, first wrong screen and its checksum`. Only the last run is kept.
- A crash during a run is in CG100P.LOG, as always.
- The pictures are `My files\Selftest 1.png` ... `Selftest 10.png`.
- `CGTEST.CGP` is a new part, 15 KB, in parts.json as wanted by default.

## For the SDK (lib/)
`cg_file_fake` (cg.h, files.c), `cg_keys_off` (keys.c) and `cg_start_keys` (sys.c): the first two do nothing until set, the third says which keys were down while `cg_init()` waited for them. Same licence, no GPL code.

## Limits
- The 02.00 checksums come from the simulator with 02.00's HOME; there is no 02.00 image for the simulator itself. The run on 02.00 in the emulator is what shows that they are right.
- A tap of AC (80 ms) that falls into the 0.1 s between two checks is not seen. Held for a second it always is; the page says "Hold AC".
- It checks what is drawn, not how it feels: speed, smoothness, the real panel, the cable, off and on, the batteries. Those are `DEVICE-TODO-short.md`.

## DEVICE-TODO.md
Of its lines (872 when this was read) the self-test answers these when a real calculator says "all as expected": 113 (the OS version line is read, and is in the result), 132 (fonts on 02.00, on a model 875), 133, 458, 474, 491, 508 (every app's pictures and texts after a
start), 621 and 628 (titration), 629, 713 (Discrete's first opening: its time is in the log), 742 (first half), 762, 774 (every part opens after a start) and 778. The lines about other sums and other screens (about 90 more, such as 241, 310,
620) are the same code on the same processor but not that very line: a good run makes them unlikely to fail, no more. The rest needs a person; the 38 that matter most are in DEVICE-TODO-short.md.

## Pictures (`docs/shots/v200selftest/`)
From the emulated calculator, each as `amber-`, `femboy-dark-` and `oled-`: `good-page.png` (the page, with the build), `good-run.png` (while it runs), `good.png` (all as expected),
`fault.png` (the build with two faults: which, and where the pictures are). All twelve looked at. The build name in them is this branch's; a release shows its own.

Inbox: no notes came. Branches in other repositories: none. For Criftal: nothing seen.
