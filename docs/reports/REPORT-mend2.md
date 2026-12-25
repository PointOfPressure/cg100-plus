# REPORT mend2: v200powertest and v1hwtest on main

**Nothing is changed here but this report.** Both suites fail on main `dcf43cb48` (138 of 139, 65 of 69). The job v200gint has mended both on its branch and lands next.
The inbox note of 25 December, 04:35, says to change neither here, so this job ends with what it found. Until v200gint has landed, main has no full pass.

**Why no landing was stopped.** The last landing passed every suite at 02:31. At 03:08 the shared toolchain got the newer gint (v200gint), so the same source has built a
slightly different add-in since. The new gint is right; it pushed two tests over an edge they were already close to.

- **v1hwtest, HwBig's four pictures:** they show the address where free memory starts. gint's variables take 16 bytes more, so `8C29ABC0` became `8C29ABD0`. Nothing else differs.
- **v200powertest, HOME before the first key:** awake 4,628 µs a second, the limit is 4,624. Measured on builds of the landings, all with the new gint: 4,176 with v200power, 4,226 with v200cable,
  4,301 with v200tear, 4,628 with v200subj, which brought v200real's watchdog.

## Left to do after v200gint: most of the watchdog's cost is avoidable

v200gint raises the limit to 4,629. The cost can come down instead. The watchdog (`cgos/src/stall.c`) holds the first timer that every sleep of a key wait tries for itself, so
each wake-up goes through gint's search once more. If it takes the first free timer from the other end (ids 3 upwards), the numbers are:

| awake, µs a second | main | with the change |
|---|---|---|
| HOME before the first key | 4,628 | **4,333** |
| HOME | 492 | 486 |
| Statistics | 379 | 373 |

The old limit of 4,167 can then stay. Tried here, then taken out again: v200powertest 139 of 139, v200realtest 45 of 45. Not all suites were run with it.

Two smaller things were tried with it and taken out as well:

- **v1hwtest** asks the running add-in for that address and compares it with the build, instead of comparing its last four digits in the picture (73 of 73 checks). The pictures then need no new
  recording each time `lib/` or gint grows by a few bytes.
- **groups.txt:** `tools/get-toolchain.sh` names the gint but asks for no slow suite; it should ask for all. `cgos/src/stall.*` should ask for v200powertest.
  No rule there can see a toolchain that is swapped without a commit: after a swap, main needs a full run.

Nothing here has run on a real calculator.
