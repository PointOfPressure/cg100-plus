# v210typeset: maths in the notes is drawn

## A better path

**Notes-only code belongs in the notes' part, and the test-only build fills the core first.** `tools/build-codemap-test.sh` makes a CG100+ 6 to 8 KB larger than the normal
one, under the same limit. With all of this job in the core that build was 1,620 bytes too large, so what only a subject's note needs moved to `CGNOTES.CGP`: a
new file, `cgos/src/notepage.c` (the note's keys and links, the page stops, the steps under each other), with `notepage.h` for what it shares with `cudb.c`.
`main` has since taken the sciences' engine out of the core, so together there is room again:

| | with today's main | free of 2,097,152 |
|---|---|---|
| CGOS.g3a | 2,038,264 | 58,888 |
| CGOS-cmtest.g3a | 2,044,344 | 52,808 |
| CGNOTES.CGP | 30,772 | (no limit) |

For v210tex: its letters belong in `CGNOTES.CGP` too. The maths parser (about 8 KB) could go there once the installer offers that part; until then My files' sheets need it in
the core.

## What was wrong, what changed, how it was checked

The same page before and after: ![before and after](../shots/v210typeset/before-after.png)

| Wanted | It was | Now | Checked by |
|---|---|---|---|
| Nothing cut by the edge | A page turn moved by the screen's height, through formulas and table rows | A page ends before the first row, formula, table row or line of code that doesn't fit whole; the next page begins with it. A heading is not left alone at the bottom. A drawing may show its upper part at the bottom; the next page begins at its top | `v210notestest`: 12 formulas of different heights, words and a table; every page's edges, Full Screen on and off |
| Integrals and sums with ends | `int(f,u,0,2)` stood as typed; only x worked | `int(f,u,a,b)`, `int(f,u)`, `∫_0^2`, `sum(f,r,1,n)`, `∑_(r=1)^n`, `∏`; `[ ... ]_0^2` with its ends at the bracket | the drawn tree of each form against a written one |
| Steps under each other | Each line centred by itself | Lines that begin with = have it in one column, also with words between; a heading ends the column | the = signs are found in the picture |
| Other shapes | | `cases([[...],[...]])`, `col(...)`, tall bars, ≠ ≈ ⇒, `"words"` in a formula, `√2` and `√(l/g)` as real roots | as above |
| Space and base line | `x=2` tight, two spaces round a formula, a comma far from it | Room round = + − and functions, one word's space round a formula, a comma close to it, on the words' base line | feet and gaps measured in the picture |
| Long lines | Ran off the page | Small letters, then on in the next row before an = or a + | `v210notestest` |
| The rule | | docs/NOTES.md, "Maths is drawn", with a bad and a good example; docs/cudb.md has the forms | |
| The check | | `notes.py check`: `WARNING line N: maths typed out: ...` | 12 lines that must warn, and units, and/or, dates, values and ions that must not |

![typed out and drawn](../shots/v210typeset/bad-good.png)
![the signs](../shots/v210typeset/signs.png)
![OLED theme](../shots/v210typeset/dark.png)

**Speed** (`v210notesemutest`, the calculator build in the emulator): a page of twelve formulas: first frame 17 ms after the key, and the same picture as the
simulator. The two older page turns: 83 and 84 ms, limit 100. A topic opens in 107 ms.

**All notes there are** (815, only read, none of their text is here): the check finds 2 that are wrong, neither because of this job (a link to a heading that
isn't there, a table too wide), and 1,944 lines of typed-out maths. Those are the next jobs' list.

**Calculate and the apps are unchanged**: they use `casio_face`; the spacing is only on between `m2_notes_face(true)` and `(false)`.

## Inbox notes acted on (27 Dec 15:55)

1. Tables at full width (v210tables) were in `main` already and are in this branch; `draw_table` and `table_size` are untouched.
2. No choice of letters here. All that has a shape (letters, brackets, the big ∫ ∑ ∏, their sizes and gaps) comes from one table, `face_t` in
   `math2d.c`: `casio_face` for the calculator, `notes_face` for the notes. v210tex fills the second one.

## Good to know

- In `v210notesemutest` the third page of Simple Harmonic Motion is compared below the drawing only: the page now stops with the whole drawing in view, so it is
  moving. That it moves is checked too.
- `latetest` counts a check for each function the core calls in a part, and moving the code made those fewer. It now also turns pages, covers the answers and finds a
  word in a note. That found a fault of the move at once (the label "Find:" was kept by `popup.c` after its part had closed), which is mended.
- `latecalltest` took half of a constant (the address of the division function, behind a switch in Python's code) for a call. A word that is a known function's address is
  no call now.
- `v200teartest`, "pace: files, OLED full" (43 frames, 44 needed), is below on `main` as well: REPORT-v210newcore.md.
- Three of the 225 checks in `v210notestest` measure Casio's letters and need the OS image; GitHub skips them.
- `√|a|` keeps a plain √: write `sqrt(abs(a))`.
- Not run on a real calculator. What to look at is in the list of device checks.
- Branches in other repositories: none.
