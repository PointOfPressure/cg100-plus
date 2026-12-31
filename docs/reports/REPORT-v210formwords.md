# Job v210formwords: the words of the forms outside Mechanics

82 forms and 435 rows have a look now, in English and five languages. **Not every form has one.** Run in the simulator and the emulator only, not on a calculator.

**Not mergeable as it is:** the full `run.sh --touched` fails, with about 70 suites below their baselines (below, "The other suites").

![six of the forms](../shots/v210formwords/forms.png)

## A better path

- The sciences (about 370 forms) already hold each row's name, letter and placeholder in their own tables. A look for them should be made from those,
  with only the sentence and "What Is This?" written new. Writing the names a second time would leave two copies that drift apart.
- Only Solve a Question and the Formula Solver draw looks. The working tools, sciences and Computer Science need that wired first (v210formall):
  data written for them now could not be seen or checked, so none was written.
- The Show Me lessons press the keys of the forms as they were. Rewrite them for the new look together with the layout.

## Done

| File (cgos/src/) | Forms | Rows |
|---|---|---|
| lk_pure.c: Solve a Question, pure | 33 | 176 |
| lk_stat.c: statistics | 10 | 76 |
| lk_fpure.c: Further pure, complex numbers to hyperbolics | 23 | 89 |
| lk_fmore.c: Further pure, eigenvalues to surfaces | 15 | 87 |
| lk_form.c: Formula Solver, Arc & Sector | 1 | 7 |

The Formula Solver's Triangle opens Solve a Question's Triangle, which is in lk_pure.c.

Beyond the data: each lookup is chained from the one before it, the build's list of files has lk_*.c, and Three Sets (Venn) takes its look with both boards.

## Not done

- Binomial Distribution and Mean, SD, Outliers: written, then taken out (they are in the history). The new answer page shows 3 significant
  figures, so a variance of 3.744 read 3.74; v210ocrmathstest holds those exact. **To decide:** the other statistics and pure forms with a look
  show their answers the same way (all the digits with FORMAT), as Mechanics already does.
- Further Maths, 47 forms: groups, number theory, counting, series solutions, numerical methods (XS_FBIN to XS_NERR) and statistics (XS_FCI to XS_FSAY).
- Edexcel's own types, 7 forms (XS_NAPPROX, XS_VENN, XS_TABLE, XS_BOTH, XS_PROFIT, XS_JOINT, XS_HIST, XS_HCURVE).
- Formula Solver: Normal, Normal: Two Values, Arithmetic and Geometric Series. Each has keys of its own (P(X<x) turned round with OK; the "First terms"
  row) that the new view does not have, so a look would take them away.
- Equation's working tools, decision, Computer Science, GCSE maths, the three sciences and GCSE sciences.

## How sure the words are

The rows were named from each form's field list and help text in x_eqx.c. **The solving code behind each row was not read**, which the job asked for.
The check below compares rows with the engine and measures them; it cannot tell whether a sentence says the right thing. Worth a second reading:

- Springs and Damping: "T per e" for the two strings.
- Euler's Method: "Or y one step on".
- Matrices: the second matrix "or a shape".
- Normal Distribution: the two "known value" rows.
- Venn, three sets: the two "Independence" rows.
- The five languages: written by the agent, not read by a speaker.

## What changes for a student

- In these forms some rows are under More, and EXE and the arrows follow the new view.
- While a Show Me lesson plays, the new looks stand down and the form is as before, so all 176 lessons still end as they say. The student sees the new
  look when they open the form themselves.

## Drawings that would help

Normal curve (Normal, Normal Test); binomial bars (Binomial, Binomial Test); Venn circles; two-way table; triangle; arc and sector; circle and chord;
area under a curve (Area, Integrals, Simpson's Rule); Argand diagram (complex numbers, loci, polygon); polar curve; springs.

## Checks

- tests/v210formwordstest.py (new, run by name): every look's rows against the engine, and the fit of each name and sentence in six languages:
  2442 of 2442.
- v210formlooktest 5435 of 5435, v200langtexttest 161 of 161, v210ocrmathstest 161 of 161.
- All four builds succeed; the calculator build plays its 176 lessons.

### The other suites

`run.sh --touched` was run before the two looks above were taken out, on a very busy PC, and failed. It was not run again: the main cause stands.

- **Most are old suites that expect the old screens:** row labels such as "From=", the old answer page, the order of TOOLS (a form with a look
  adds "What Is This?"), pixels of the type lists. SIM_ROWS=1, which v210formlook used, is enough for only a few (oct21stattest, edxfix2test,
  roundhalftest); the rest need their expected screens and keys brought up to date, one by one. That goes with the layout job (v210formall).
  I read a sample of the failures, not all of them, so a real fault could be among the rest.
- **A real gap, partstest (545 of 545 without my change):** with the symbolic maths file damaged, a form with a look can say nothing, or say so
  only the first time. Probably the new view finds that a row is "missing" and never reaches the message; not proved. It is in the view, not in
  the words.
- **Not explained, v200realtest "stuck-usb":** the freeze message for a stuck USB handler is not recorded. It passes without my change and
  failed twice with it, although its keys touch no form. Needs a look before merging.
- **Also fail without my change:** v200realtest "short: 50 KB", v200selftestemu "AC: from the first check", latetest's "no pointer into a pack".
- **Not sorted:** the timing and animation suites (perf2test, costtest, v103perftest, v210perftest, v200animtest, v200stoptest,
  v200eqfastemutest) and partsgiactest.
- One expectation changed: latetest now expects the look's part to unpack with Eigenvalues.

No notes in the inbox. v210formlook merged at the start and again at the end.

## For Criftal

Nothing found.
