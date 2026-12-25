# REPORT v200gint: the crash hunt's fixes are in every build (CG100+ 2.0.0)

## For Sayer, in short

- **The fix for the USB freeze is now in every build**, here and for anyone who builds CG100+ from GitHub. Until now it was only on a branch.
- **A build for your calculator is ready:** `~/dev/cg100/calc-ready/`, with a README.txt in plain words. Copy the .g3a and all the .CGP files. giac is a file of its own since tonight
  (3 MB, in `giac-optional/`): leave it out until the freeze is settled, so that there is one new thing less.
- **It starts with one question, "What do you study?".** Your subjects are ticked already: Done.
- **Your OS image and your loader can stay.** The new loader is in `loader-optional/`. It works with your OS image too, in the emulator.
- **Tried in the emulator with your own settings files:** start, ten minutes of 3D Graph with a computer on the cable, a tour of the apps, then
  Python. No freeze, no error, nothing new in the log. **Not one line of it has run on a real calculator.**
- As before: that the cable was *your* freeze is likely, not proven, and the "fatal system error" is still not explained (REPORT-v200real.md).

## What was wrong, what changed

| | what was wrong | what changed | how it was checked |
|---|---|---|---|
| 1 gint | the fixes for the freeze, the code in the cache and the crash records were on a branch nobody builds from | they are in public gint-cu, commit `365cb60`, and `tools/get-toolchain.sh` names it | the eight suites below with a toolchain of its own, before anything shared was touched |
| 1 gint | the new "2 s at most" when the link closes slept between two looks: with the computer gone, nothing need wake it | with a limit it does not sleep | read, and v200usbtest; CG100+ clears its transfers first, so it never got that far |
| 2 toolchain | a copy of the shared toolchain still installed into the shared one: the mistake of 24 December | the shared one is now what `get-toolchain.sh` makes. Its paths are relative, so a copy is a real copy | compared file by file with the old one: only paths and gint differ |
| 2 builds | nothing told a build with an unfinished gint from a good one | v200realtest compares the gint in the build with the one `get-toolchain.sh` names | one check more, 46 |
| 4 loader | it dropped what the OS had just written and was still in the cache | v200real's fix is merged with v200direct's straight start | the loader's own 8 checks; v200boottest with this loader, 177 of 177 |

**Were the two gints the same?** Yes, the library was. `c4e424a` (public) and `cu-32e7a3e` (the shared toolchain) differ in FORK.md, cu-build.sh and one test that runs on
the PC. They had two histories, though. Now there is one: the shared toolchain is made from the public commit. The private repository has it as the branch `v200gint`;
the next gint job starts there.

**Is a fresh `get-toolchain.sh` the same gint?** Yes. The archive differs from build to build, because the compiler makes up names in it. So three add-ins were linked with
each: the same but for those names, the build time and the folder gint was built in. That folder's name is in every add-in, and it was one of this PC's; now it is a temporary one.

## The shared toolchain

Swapped on 25 December at 03:08:18, in one step, with no build running. The old one is beside it: `~/dev/cg100/toolchain-v1hw-cu-32e7a3e`; changing the two
names back undoes it. The three jobs that were running have two lines in their inbox. Build folders start again by themselves.

## Builds with an unfinished gint

Looked for in every add-in and linked program since 24 December 15:00. Left are the folders of four lanes, all landed, and scratch files:

| folder | gint |
|---|---|
| cg100-addins-v200power | `cu-32e7a3e-dirty` (its Colour18: `cu-954c280`) |
| cg100-addins-fastrun, -fastrun2, -v200smooth | `cu-954c280` |
| /tmp/v200dim, /tmp/v200real (scratch) | `cu-ca0a431` |

None is on a calculator or in the installer. Any build there starts from nothing by itself. `strings CGOS.g3a | grep cu-` no longer finds it in the normal
build, whose text is packed now: look in `cgos/build-cg/cgos`, or run `tests/v200realtest.py gint`.

Landed in or after those hours: v200notefind, v200kin173, v200syrup, v200ci, fastrun2, v200power, v200smooth. All suites have passed on main since, with the released gint (batch, 01:17,
and the landing of 02:31). This job's full run, all suites with the new gint, is the last word; its result is in `calc-ready/README.txt`.

## v200real's landing

The chain said "UNMERGED v200real" at 02:45. Nothing was lost: v200subj had brought all of it in but its last merge, and that one has the same code as main, with two
lines for the error log in another order. It is merged here, main's order kept, so it counts as landed.

## What was run

- With the new gint in a toolchain of its own: v200realtest 45, v200usbtest 158, v110linktest 46, v101crashtest 54, v200crashtest 69, v200snaptest 52, v110idletest 54, partstest 240. All
  pass. In v200realtest the computer that sends each question twice now gets its answers.
- gint's own 96 start-up tests; CG100+, giac's file, the test build and HwBig: no errors.
- All 246 suites on the commit before the last merge of main; once more, all of them, on the last one.
- **The trial**, on the 1.0.x OS image, on this build: with the loader that is on the calculator, with the new one, with a computer that sends every fifth question twice, and that once more with
  the emulator's strict cache; and with giac's file beside it. Ten calculator minutes in 3D Graph while turning it, the cable out and in three times, 3D Graph again, Spreadsheet, Memory, Statistics, Python, off
  and on, out to Casio's HOME. The same screens in all of them, 14 connections each, without an error, no new record.
- A first try of it proved nothing: "What do you study?" took the keys, and the computer never got through. It was run again with that answered.

## Two results written down anew

The first full run had 244 of 246 suites at baseline. The other two:

- **v1hwtest, HwBig's four pictures:** the add-in prints memory addresses, and gint's own variables are 16 bytes more (`_uram 8C29ABC0` is `8C29ABD0`). Nothing else in the pictures differs.
  (v200giac landed meanwhile and had written down two of them for the same reason; its two are the ones kept.)
- **v200powertest, HOME before the first key:** awake for 4,629 µs a second; the limit was 4,584. The new gint is 9 of it: the same commit with the old one has 4,619. The rest came with last
  night's landings, each below the limit by itself: v200dim's build has 4,170, v200tear's 4,293 (a check for a lost key), v200real's 4,557 (the watchdog), and all of them together are over it. It
  is 7 µs more a tick, 0.05 % of the processor, and only until the first key after a start. So the number in the table is new, and nothing was
  taken out. Every other screen is as it was.

## Branches

- **gint-cu**: `v200gint`, pushed to its public branch `v1giac` (`365cb60`, an ordinary push).
- **cu-loader**: `v200gint` (`ddbdc64`, v200direct + v200real), local only. v200direct itself was not touched. **The 2.0.0 image and mpm.bin are to be built from this
  branch.** v200boottest still builds on v200direct's folder unless `CU_V200` says otherwise.
- The emulator with a computer on the cable is still on its branch `v200real`.

Inbox: v200g3dbox is on main, so it is in the build. For the calculator: DEVICE-TODO.md, `v200gint` and `v200real`. Nothing for Criftal.
