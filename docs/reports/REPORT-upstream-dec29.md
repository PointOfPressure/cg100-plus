# Upstream's main merged (29 December 2026)

PointOfPressure/cg100-plus `main`, 7bc82ce1e: 1,174 commits since the last merge. Version stays 2.0.2.2, above upstream's newest release (2.0.2).

## What it brings

- The core is packed: 1,264,544 of 2,097,152 bytes. Casio's apps moved into a part, `.CGCASIO.CGP` (required). New parts too: `.CGFORMS.CGP`, `.CGPY194.CGP`. `.CGPROB.CGP` is gone, Prob Sim is in `.CGCASIO.CGP`.
- Notes for every subject (about 1,350 pages), a glide for the selector and long names, more exact answers, OCR and MEI formula booklets, more Python and numpy.

## Where both sides had a version

| What | Kept | Why |
|---|---|---|
| Top bar | upstream's | on every page, ours was in Calculate only; it can also hide while scrolling |
| Letters | Casio's only | The rule here: no other font. Upstream's name font, reading font and TeX font are left out |
| Curves solver | upstream's | it answers all of our Simultaneous cases |
| Power-off effects | upstream's list | upstream took out Shutter, Dissolve, Glitch, Rings, Theme and Minimal |
| Graph lines, equations in Graph&Table, Vietnamese, E-CON5, background pictures, Prime Factorization in TOOLS | ours | upstream has none or less |

The full version (`casio-latest`) also keeps its lock screen, eActivity with LaTeX, Question's categories, its logos and the redesigned themes. All notes, upstream's too, are eActivity pages as well: 1,806 pages in 65 folders, 3.4 MB.


## Bugs found on the way

- HOME's search crashed on a row of GCSE notes when the subject wasn't on HOME (`subject_there`, catalog.c).
- A form of Discrete opened the wrong page from eActivity (`cs_facts_n`, compsci.c).
- A formula wider than its row in Notes was cut without an indent (cudb.c).

## Know before you use it

- A background picture has to be chosen again: its settings moved.
- What a part file needs: core and parts from the same build, as always.

## Checked

Simulator with the OS image on a PC: the full run, then only what was red. Without the image: `cgos/tests/run.sh --public`. Not run: CASIO's OS in the emulator, and a calculator.
Red before the merge as well: ux2test, ux9test, v101pythontest, v101filestest, v200disctest.
