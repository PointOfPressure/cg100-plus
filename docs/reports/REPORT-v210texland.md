# v210texland: maths in TeX's letters, onto main with the packed core

v210tex (docs/reports/REPORT-v210tex.md) is merged with its own commits. Then 12 finished notes were looked at with this build. That showed four mistakes in how
`tex.c` sets formulas, and one in how long formulas are laid out. All five are mended.

![before and now](../shots/v210texland/before-now.png)

## The merge

| | |
|---|---|
| `cgos/CMakeLists.txt` | main's lists, with `tex=`, `texm=`, `texl=` in LATE and in CGFONT.CGP. |
| `docs/PARTS-FORMAT.md`, `README.md` | Both texts |
| `baseline.txt`, `public.txt` | main's, then what the suites count now. Lines of `public.txt` that merges had doubled are out |
| The packed core | `CGFONT.CGP` (239 KB, six packs) loads as before: `partstest`, `noparttest`, `packcoreemutest`. Of `tex.c` the core has only the four stubs that open the part (36 bytes each, `cgos.map`) |

## What was wrong in the notes' maths

| What was wrong | What changed | Checked by |
|---|---|---|
| A power that has an index in it was drawn **below** the line: e to the −Ea/RT, or m to the bₙ. An index with a power in it was drawn above. The list of what is raised was `static`, and the inner one wrote over the outer one's | Each has its own | `v210textest` rules, 5 checks |
| A formula in a sentence that is wider than its row was **cut off at the right**: 11 of them in 10 of 815 notes, all at Large | It is in the next smaller letters, as a table already was. One on its own line still goes on in the next row first | `v210textest` sizes, 6 checks |
| ∫ in a sentence from 0 to π/2: the 0 touched the 2 above it | Two rows between them, as between a power and an index | `v210textest` rules |
| [ ] from 0 to π/2, at Small: the same | The same | `v210textest` rules |
| X ~ N(50, 4²): no room round ~, because it is typed in quotes | The room of = | `v210textest` rules |

All of them were in v210tex already. Run on v210tex's own simulator, at least one new check fails for each of the five.

## The notes that were looked at

Every screen of these was drawn in Light and OLED, Small and Large. Each was looked at in one of the two themes for each size, and a script found the letters in the same places in
the other: Maths H2, E6, N2; Further E5, B8, 8.05, A1; Physics 3.7.3.2,
3.9.2.3; Chemistry 3.1.9.1b; Biology 3.7.2; Computer Science 4.6.5.1.

Also, `notes.py check` went through all 815 notes at Small, Normal and Large: no formula is wider than its row any more.

The notes are on another branch and use `**$$...$$**`, which that branch's `cudb.c` reads and this one doesn't yet. So they were looked at with this build plus that one change.
**It has to land with the notes**: without it those lines show as text with dollars.

What is left is in the notes, for their own branch:

| Note, line | What |
|---|---|
| chemistry/0.8-given-learnt.md, table at 12 | 416 px wide, the page has 384: cut at every size |
| physics/3.6.1.4-resonance.md, 58 | Links to a heading "Damping" that 3.6.1.3-shm.md doesn't have |
| physics/3.9.2.3-blackbody.md, 33 | The label "4000 K" stands on the blue curve |
| further/E5-inverse-trig.md, 43 | The = between two formulas is a word, so it is bold and close: put it inside the first |
| further/B8-demoivre.md, 66, 73, 74, 75 | cos(θ)⁴: print has cos⁴(θ): `cos^4(θ)` |
| maths/N2-normal.md, 45 | At Small ": 0.9" begins a row: put the colon inside the ** |

## Not done

- **Nothing was run on a real calculator.** v210tex's four lines in DEVICE-TODO.md stand; one is added for these mends.

No other repository was changed.
