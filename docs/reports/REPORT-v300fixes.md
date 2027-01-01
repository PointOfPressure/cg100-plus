# v300fixes: the last reports before 3.0.0

## What people will notice

- **3D Graph and Conic Graphs** open after forms, a photo and notes, instead of "Can't open Casio's apps: Not enough memory".
- **Catalog hints** show every value SolveN, Solve, FMin, FMax, RanList, RanSamp, RndFix and InvNormCD take.
- **Integrals of cos(ln x), sin(ln x)** and x^n times them are exact, with by parts twice in the Working.
- **Arithmetic Series** finds a and d from two terms, each given with its number.
- **Other languages:** Period, Frequency and Range are no longer the full stop, a count and a span inside a Working (#184).
- **HOME search:** a science form typed by its whole name is first (#195, part 1).

## Not reproduced

"Can't open A-level Maths, not enough memory" on 2.0.2: on main nothing refused A-level Maths or Further Maths, at the
calculator's real memory, with everything in the job's list on. The refusal above was the one found. `v300memtest` keeps
the walk. Not tried on a real calculator.

## Decide if you want it otherwise

- Typing **rate** now shows Biology's Rate first and derates() second: Rate is that form's whole name. The same for
  percentage, density and pressure when Biology or Physics is taken. I changed the one check that expected derates().
- **Mean and SD** and **Critical Values** now open the science's tool first for somebody who takes that science.

## For Criftal

- With GCSE Maths and the sciences all taken, GCSE tools come second for percentage, density, pressure and rate
  (`tests/gcsesearch.py`: first place for the papers' words 369 to 363).
- In French, the typeset science Working's headings (Period, Wavelength) and parts of "The values don't agree" stay in
  English. It was so before.

## Left

- #195's second point (a science name above a maths search word) and "tablet" matching "table": not in this job.
- `opt1test` 404 of 409, and `nov2fix1`, `nov2fix2`, `pfix4` below baseline: the same without these changes.

## What was run

The simulator and the suites of each change. Nothing on a real calculator. No inbox notes.
