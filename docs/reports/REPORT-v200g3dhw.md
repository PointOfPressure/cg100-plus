# REPORT v200g3dhw: 3D Graph, empty the second time (CG100+ 2.0.0)

**In short, for Sayer.**

- **Found and mended. It was not the calculator's hardware.** It is a plain fault in 3D Graph that happens every time, on any calculator and in the
  simulator too, if you leave in one particular way: draw, **BACK to the Function tab, then HOME**, open 3D Graph again, draw. The box is there, nothing is in it.
- **Why:** leaving the app gives the graph's points back to memory. The app kept the note "the graph is ready" all the same, so the second time it went
  straight to the graph without working the points out.
- **Why nobody saw it before:** every try to repeat it pressed HOME on the graph itself. That way was right.
- **Now** the points are worked out again, and the graph is as you left it: same angle, same zoom. Casio's own does the same (measured).
- **Not run on a real calculator.** Seen in the simulator and with your calculator's exact build of 25 December on Casio's OS 02.20 in the emulator.

Your build of 25 December, Z=X², BACK, HOME, 3D Graph, drawn again:

![before](../shots/v200g3dhw/before.png)

The same keys now:

![after](../shots/v200g3dhw/after.png)

**To check on the calculator, five lines:**

1. HOME, 3D Graph, type Z=X², draw it, and turn it twice with LEFT.
2. BACK (the Function tab), HOME, 3D Graph, then the tab key: the graph is there, turned as you left it. On the old build this is the empty box.
3. The same with HOME pressed on the graph itself, and with Calculate opened in between.
4. If a box is ever empty again, look whether **its lines** are there. Lines but no surface: this fault. No lines either, only letters: memory (v200g3dbox).
5. Then say which key you left with, and run `cg100-remote LOG`.

## What is proven, what is only likely

**Proven**

- The fault, with the calculator's own build (the same file) and your settings: after BACK, HOME, 3D Graph and draw there are 0 surfaces in memory and "the graph is ready"
  is still set. Drawing again after another BACK does not help; only changing a row, the window or a setting does.
- It does not depend on speed, memory or the cable (below), and the mend cures it: the same keys, 7,528 blue pixels again, before 0.
- Random keys: 45 of 150 walks ended in an empty box on the old build, 0 of 300 on the new one.

**Only likely**

- That you pressed BACK before HOME. "I went out of app, drew it again" fits, and nothing else I tried gives this picture, but the keys were not recorded.

**Not explained by this**

- The freeze and Casio's "SYSTEM ERROR" of 24 December. A graph without points does not write anywhere it shouldn't. Those are v200real's.
- The empty page of 24 December (letters, no lines) is the other fault, memory, which v200g3dbox mended.

## A better path

"The graph is ready" (`live`) and "its points are in memory" are two notes about one thing, and they could disagree. Both ways into the Graph tab now go through
one function, back_to_it(), which looks at the points themselves. The next step would be to keep no such note at all and compare the rows, window and settings with
the ones drawn. It would also remove a dozen `live = false` lines, but each one is measured behaviour, so it is not a change for just before a release.

The wider lesson is in how it was looked for. The reports said "only on the real calculator", so memory and hardware were looked at first, by this job too. A walk of random keys
with one question ("a box and nothing in it?") found it in the plain emulator within a minute. It is now part of the tests and comes first next time.

## What was wrong, and what changed

| | before | now |
|---|---|---|
| draw, BACK, HOME, 3D Graph, draw (`g3d.c`, go_graph) | the Graph tab without points: an empty box | the points are worked out again, the view as it was |
| the tab key, over a graph that was there already | the tab bar stayed hidden | shown, as on Casio's (measured) |
| + off: another app in between | still the graph | the Function tab, first row lit, the View Window before the graph, as on Casio's (measured) |
| `look()`: "this screen is on the display already" was remembered after leaving | could have drawn only the rows of the plot over another tab | forgotten when the tab is opened. Found by reading, never seen |

With the + on, another app in between keeps the graph, as before.

Casio's OS, the old build and the new one, + off, after another app:

![after another app](../shots/v200g3dhw/another-app.png)

I also tried leaving and coming back in Conic Graphs, Graph & Table, Recursion, Statistics, Distribution, Equation and Inequality, in the simulator: all of them
show the same thing again. Only 3D Graph had the fault.

## Every buffer and piece of code in the second drawing

Addresses: 0x0030.... is the add-in's code, mapped by the TLB; 0x0811....-0x0815.... its static data, mapped too; 0x8C...... memory by P1, through the cache; 0xAC...... the
same memory by P2, past it. Read in the emulator in both drawings (the build of this job, Femboy Dark). "Same" means the second drawing has it at the same address.

| what | where | reached by | second time | right on the hardware, because |
|---|---|---|---|---|
| 3D Graph's code (g3d_run, back_to_it, g3_make, g3_points_step, g3_render, picture) | 0x0035D000-0x00422000 | TLB, instruction cache | same | It is in the core, not in a part: nothing is loaded, moved or written over it, so the instruction cache cannot be old |
| `live`, `tab`, `stage`, g3_npa, the rows (g3_fn), the window (g3_vw) | 0x081270C0, 0x08126EF0, 0x0811F57C, 0x08126C54, 0x08126CF4, 0x08126C70 | TLB, cache; only the CPU | same | One reader and writer. **Here was the fault: live = 1 with g3_npa = 0** |
| the patches (g3_pa) and each one's points and codes | heap, 0x8C3EB714 | P1, cache; only the CPU | freed at HOME, NULL when opened again; now allocated again, same address | calloc: old contents cannot show. Before the mend it stayed NULL |
| the work of the points (wk, cut, fx, rowtext) | heap; the pointers at 0x08126C60, 0x08127BC8, 0x08127BA4 | P1, cache; only the CPU | freed and allocated again | calloc, or filled with FF before use; closed in g3_free() with the pointers set to NULL |
| lines and points outside the grid (g3_loose) | heap, 0x0812717C points to it | P1, cache; only the CPU | freed; none for Z=X² | realloc; read only up to g3_nloose, which goes to 0 with it |
| the letters X, Y, S, T (ev_vars, gt_vars_spare) | 0x08118FD4, 0x08125FB8 | TLB, cache | same | Kept and put back around every step |
| g3_render()'s tables and pieces | heap, given back after each picture | P1, cache; only the CPU | allocated again | Set to 0 or filled before they are read; no memory is said (v200g3dbox) |
| its small tables (basis, row0, M) | 0x08147D70, 0x08147E64, 0x08147F24 | TLB, cache | same | Worked out at the start of each picture |
| the plot as it was drawn (`kept`) | heap, 0x8C3FC2A4 | P1, cache; only the CPU | freed when the tab is left, allocated again, same address | `kept_is` goes to "none" with it, so it is drawn before it is copied |
| gint_vram | 0x8C2000A0 | P1, cache; then the DMA in Light | same | The DMA driver writes the cache's lines back and waits for that before it starts |
| the themed page (fbuf) | 0xAC2D39A0 | P2, no cache; the DMA | same | Its lines were purged once when it was allocated, and nobody writes it by P1; the DMA before is waited for |
| the DMA to the panel | physical addresses of the two above | DMA channel 0 | the same path as for every other screen | dma_transfer_wait() before the page is touched; its sleep goes on until the end interrupt |
| the stack | 0x8C15FB30 and up at the key wait | P1, cache; only the CPU | same | The same depth both times |
| parts (CG*.CGP) | - | - | - | None is used. parts_make_room() only closes idle ones |

A cache fault would need a second reader (DMA, or code that was loaded). There are only the two pages in the DMA's rows, and an old page there would show an old
picture, not a clean box without a surface.

## How the emulator can show the next one

`cgos/tests/v200real_emu` had the caches, both TLBs and freed memory filled with A5 (v200real). New there:

- `fill=LO-HI:PATTERN`: memory as something before us may have left it, before CG100+ starts. PATTERN is a byte, a few bytes, or `rnd7`: random, always the same for
  that number. The emulator's memory is all 0 at power on; a calculator's is not.
- `poison=ADDR:PATTERN`: freed blocks filled with that instead of A5.
- `CG_IPS=`: a slower or a faster calculator.

**The tool to start with** is `python3 tests/v200g3dhwtest.py --walk 0 300` (about a minute): random keys and paces, and a picture that must not come.

What it still can't show: a DMA that takes time (it is over at once), and the panel. I checked the DMA's order by reading gint and theme.c, not by running it.

What I ran on the calculator's build before the cause was known, HOME pressed on the graph; every one was drawn right, so none of these is the cause: freed memory filled;
the caches on; both; twelve patterns in all of the heap from before the start; a computer on the cable at six moments; 8 to 100 million instructions a second with keys held for
60 to 900 ms. The only finding was the loader dropping the data cache as it starts an add-in, which is known and mended on its branch v200real.

## Tests

- **New: v200g3dhwtest, 140 checks**, half a minute on an idle PC. Ways out and back in the simulator (three themes, + on and off, turned or not); three ways in the emulator, and all of
  them with four patterns in memory and the caches on; 48 random walks. The old build fails 78 of them.
- **v1g3dtest, 9 frames more**, from Casio's OS 02.20 in the emulator: opened again after BACK and HOME, turned and zoomed, after another app. Where a surface is in the
  picture ours is smooth and Casio's is made of flat pieces, as before, so those are allowed the difference measured.
- v200g3dtest, v200g3dboxtest, v200smoothtest, v200realtest: as before.
- public.txt had a few suites twice, left from merges; writing it again left one line of each.

## Branches in other repositories

None. The emulator is the one of branch v200real, unchanged.
