# v210sciengine: the forms' engine in a part of its own

**The core has 59,540 bytes left; today's `main` has 7,876.** What lists, draws and solves the forms of Biology, Chemistry, Physics and GCSE Maths is now `CGFORMS.CGP` (42 KB),
read when a form or a list of forms is opened. Screens, words and answers are the same. **Nothing here has run on a calculator or in the emulator.**

| bytes | `main` with v210parterr | now | |
|---|---|---|---|
| CGOS.g3a | 2,089,276 | 2,037,612 | -51,664 |
| CGFORMS.CGP | | 42,280 | new; 57,196 in memory while it is open |
| the core and the parts, languages too | 8,220,364 | 8,210,612 | -9,752 |

## What a calculator needs now

**CGFORMS.CGP must be sent with every installation**, before CGOS.g3a like every part. It is `"required": true` in parts.json: an installer that reads that file sends it by itself and shows no
tick. Whoever copies files by hand needs it for Biology, Chemistry, Physics and GCSE Maths. Without it those four count as not installed: no icon, no row in a search, and My Subjects
names the file. Everybody gets it because it is smaller than what the core lost.

## Where the line is

- **The part:** `sci.c`, `sci_io.inc`, `sci_mr.c`, in the order they had.
- **The core:** `sci_core.c`, new: the table of the subjects, the numbers, names and key words of their forms, `sci_there`, and `sci_pretty`, which Practise uses too. A search asks for these at
  every row, and none of them opens the part.
- **What opens it:** four functions, named in seven places of the linked core: a subject's icon, OK on a row of a search, and a question of Practise's about a form (`formio.c`). None is at a key
  or a frame with the forms closed, in an interrupt, or in what shows an error.
- **It calls no other part.** Notes and Practise are called by way of three small functions of the core. A part stays in memory while one that calls it is in use, and Practise calls Solve a
  Question (820 KB): with a direct call, all of that could not be closed while a form is open.

**Why not in a file that is there already:** four files need the engine, and each can be on a calculator without the others. It would be in there four times, or Biology would need Chemistry's file.

**Memory:** the core is copied to RAM whole, so 52 KB more are free all the time. An open form takes 57 KB for the engine beside its subject.

## How it was checked

- The same keys in the simulators of `main` and of this branch: 3,424 runs, 85,977 keys (every form, solved cases, menus over them, searches, Practise, French and Italian, two themes, + off,
  random keys). No picture and no drawn text differs.
- Every suite as far as it goes without CASIO's OS, on GitHub's PC: 265 suites, 143,838 checks passed, `main` 143,811. No suite has fewer than on `main`; the 27 more are new checks.
- `latetest` closes and opens the engine between the screens of all other parts; new there: a search leaves it closed. `noparttest`, `v200subjtest`: CG100+ without the file.
- **Not run:** `partstest` has the new file's cases (missing, damaged, cut off, of another build), but needs the emulator, as `latecodetest` does. The time to open the first form is not measured.

**`latetest` itself had four mistakes that this brought out.** It took for a kept pointer what lies in small blocks that were freed (the line that mends it is `sci-boards`' own), and on a Mac
also what is in Rosetta's memory: `main` fails there for that. It also wanted each subject itself to push Solve a Question out; now the engine often does that first, and either counts. And
on some processors it never closed the engine, for it took what its own fault handler leaves on the stack for a call in progress. A pointer planted on purpose is still found.

## For the merge of sci-boards

`git merge-tree` finds the same five places in `sci.c` as with `main` alone, and one more in `sci.h` (two lists of declarations: keep both). By hand: `sci_form` and `sci_notes` run with the forms
closed, so they belong in `sci_core.c`, and so does all they use: `course`, `course_of`, `has_name`, `name_for`, `words_for` and the text functions behind them. The new `sj` and `aqa` are fields of
`sci_place_t`. Left in `sci.c`, they would build, and open the part at the first letter of a search: `latetest` fails then (a search may unpack the Catalog only).
