# REPORT v200g3dbox: 3D Graph never shows an empty box (CG100+ 2.0.0)

**In short, for Sayer.**

- **Found, and it happens again with your steps.** The calculator had run out of memory. 3D Graph did not get the memory to draw in, said nothing, and put
  the letters and the 3 and -3 on an empty page.
- **Where the memory was:** the parts of CG100+ you had used before (Solve a Question, Chemistry, Computer Science ...) stay in memory after you leave them.
  Your settings take some too (the menu animations). The first graph still fitted; the second, with one more Z=, did not.
- **Now:** 3D Graph closes the parts nobody uses. If memory is still short it draws the same graph a simpler way, which needs about 15 KB at a time. If even
  that isn't there it says "Memory ERROR" and goes back to the functions, which are all kept.
- **main had it too**, only rarer: it already closed parts before a graph (since the build on your calculator), but still drew an empty box when that was not enough.
- **Not run on a real calculator.** Everything is from the simulator and from Casio's OS 02.20 in the emulator, there with the build of 24 December too.

Before, a build of the version on the calculator: the first graph, then back, Z=X², drawn again:

![before](../shots/v200g3dbox/before.png)

The same keys now:

![after](../shots/v200g3dbox/after.png)

With almost nothing left (blocks of 65 KB, blocks of 6 KB):

![with little memory](../shots/v200g3dbox/no-memory.png)

**What to try:** solve an equation in Calculate, open Solve a Question, a Chemistry form and a Computer Science one, then 3D Graph: draw, back, another Z=,
draw, a few times.

## A better path

The root is wider than 3D Graph: an open part keeps its memory, and an ordinary request for memory used not to ask for it back. Job v200real has the
right answer to that for all of CG100+ (src/memroom.c: a request that would fail closes idle parts first). It was not on main yet, so I did not copy it;
this job is the other half: what 3D Graph does when there really is none. The two fit together. Once both are in, `part_malloc()` (parts.h) and
`parts_make_room()` in g3d_points.c do nothing that malloc doesn't, and can go.

**For whoever merges second:** v200real writes a line into the error log in the places in g3_render() that this job changes. Keep this job's code, and
the log line in `no_room()`.

## How it was found

The version on the calculator (commit 605730b) in the emulator, with the settings and stored graphs of a real calculator. Fresh, all the steps work. After an
equation, a question and a Computer Science form the first graph is there and the second is an empty box. Free memory when it failed: 34 KB, 23 KB in one piece.
The other suspects are out: it is the same in a light theme and in black ones, and with Graph Lines Casio and Smooth.

## What was wrong, and what changed

| | before | now |
|---|---|---|
| g3_render(): no memory for its lines and tables | nothing drawn, "done" | false, and `g3_no_room` says why |
| the full picture: no memory for each pixel's pieces | nothing drawn, "done" | the quick picture, with every point |
| the quick picture: no memory for its list | nothing drawn | with fewer points, up to three times |
| the Graph tab, Trace, Zoom, Rotate, sections | the letters on an empty page | out of the tool and the tab, "Memory ERROR" over the Function tab |
| 3D Graph's own requests | plain malloc | parts that are only open are closed for them |

With enough memory nothing changes: v1g3dtest compares 3D Graph with the OS's own frames, v200g3dtest the times.

## Tests

New suite v200g3dboxtest, 225 checks: the steps above in the simulator (four themes, both kinds of lines, seven limits on memory); in the emulator the calculator
build after other apps, with another app in between and a third graph (three themes, both kinds of lines), and with sixteen amounts of memory left. Each time the
box's lines and the surface's colours are counted, or the message is read.

| the emulator's part, 57 checks | passed |
|---|---|
| the version on the calculator | 39 |
| main before this job (1fbbf84) | 52 |
| now | 57 |

Size: the core is 516 bytes bigger. No notes were left in the inbox.

## For other lanes

- Opening 3D Graph itself, and other apps, can still say "Memory ERROR" while idle parts hold the memory. v200real's malloc mends that.
