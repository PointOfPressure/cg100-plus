# critpythonfix: what the critic of Python and Memory found on 25 December

11 things were on the list. Each was tried again on `main` (`3bf2fc142`) first. **Ten were still there and are mended, number 9 but for two short moments
(below). Number 2 (one AC doing two things) had come right already** with `dfdb79e50`: 96 runs, none did it. It has a test now.

- Tests: `critpythonfixtest` (33 checks in the simulator, from HOME by keys) and `critpythonemutest` (CASIO's OS and the real add-in in the emulator, AC held for
  30, 100 and 200 ms and for 1.5 s). The interpreter's answers are checked against the PC's own Python (`py129libtest`, `py129safetest`).
- With the + off Memory's menus are CASIO's. The empty prompt (6) is the one change that is there with the + off too.
- **Nothing here has run on a real calculator.** What only one can show is in the maintainer's list of things to try.
- Pictures: before on the left, after on the right.

## Decide, or know

1. **`sort()` keeps the order of equal things**, as Python on a computer does. CASIO's Python doesn't, so with the + on a list with ties can come out in another
   order than on a CG100 without CG100+. docs/PYTHON.md says so.
2. **AC in the middle of writing a file leaves the old file**, whole. A script that writes a file in a loop, a piece each time it opens it, still stops between two of them.
3. **Main Memory's TOOLS has one entry left, Delete** (Save As too on a Geometry drawing). Backup and Save As only ever said to use CASIO's own app.
4. **Leaving through "CG100+ is not answering" still can't save.** That message now never comes for a script. For anything else that hangs, the calculator may be stuck
   inside a storage write, and saving then could break the file. What was there at the last pause of a few seconds is kept.

## Scripts

1. **AC stops every script** within about a second, with KeyboardInterrupt, its line and the prompt: sorts, sorts by key, files written, read and listed, print, the turtle.
   AC used to be looked for between the interpreter's steps, and a sort or a file is one step. Now the 16 ms tick sees the tap and asks for the next look, a sort looks
   while it compares, and a long file is written 4 KB at a time. One call of the OS used to make a 200 KB file and fill it with zeros: 1.6 s in which no key is seen.
   A file of 200 KB takes about 2.5 s to write.
    ![](../shots/critpythonfix/01-ac-sort-by-key.png)
    ![](../shots/critpythonfix/01-ac-files.png)
2. One AC, one thing: not there any more, see the top.
3. **A long step is no hang.** The critic's sort of 120000 numbers ends in under 30 s (a merge sort, each key worked out once). Sorts that went on for 45 s
   and more brought no message and stopped at AC. A script also saves what is still to be saved a few seconds after the last key: after a reset in the middle of one,
   CG100+ opens at HOME and not in the welcome tour.
4. **Answers as on a computer**: counts in `re` (`a{2,3}`), `"{:,}"` and `",.2f"` with decimals, `round(Fraction(22,7),2)` is Fraction(157, 50).
   0.1+0.2 still prints 0.3, as CASIO's does.

## Python and Memory

5. **Rename keeps a long name whole.** It can be as long as it was, not longer.
    ![](../shots/critpythonfix/05-rename.png)
6. **EXE on an empty prompt** is a new prompt.
    ![](../shots/critpythonfix/06-empty-prompt.png)
7. **CATALOG**: sys has its words, struct has pack, unpack and calcsize, os has path.exists. The list had a fixed size and the last ones fell off; it is counted now.
    ![](../shots/critpythonfix/07-catalog-sys.png)
    ![](../shots/critpythonfix/07-catalog-struct.png)
8. **docs/PYTHON.md**: the line about CATALOG's explanations is gone, decimals are said as they are (kept as on a computer, printed to fewer figures), and "AC stops any
   script" is true.
9. **ON soon after SHIFT AC with the storage full.** ON is now remembered when it is tapped between two looks of the save. The critic's case, ON after 5 s, brings the screen back,
   and so did every ON from 1.25 s on. **Left:** a quick tap that falls wholly inside one storage write (up to 0.17 s, about a second after AC), or in the first 30 ms of
   the OS's own power-off, is still not seen by anybody; the second ON works.
10. **Memory offers only what it can do**, and after Copy or Move the screen says "[TOOLS]:Paste Here".
    ![](../shots/critpythonfix/10-main-memory-tools.png)
    ![](../shots/critpythonfix/10-paste-here.png)
11. **Looks**: a long name ends inside Delete's box; it makes only itself small in the list; Undo of the only change takes the star away; the text editor's sign is a small a while
    small letters come.
    ![](../shots/critpythonfix/11-delete-long-name.png)
    ![](../shots/critpythonfix/11-undo-star.png)
    ![](../shots/critpythonfix/11-small-a.png)

## Left

- The two short moments of number 9.
- The critic's other notes on Python (slices with a step, `.title()`, Counter) and HOME's search words were not part of this job.

No branches in other repositories, no notes from the inbox, nothing for Criftal. `lib/` is unchanged.
