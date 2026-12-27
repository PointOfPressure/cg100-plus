# A-level Biology for Edexcel and OCR A (branch v210bio)

Edexcel is one setting for two courses, Biology A (9BN0) and Biology B (9BI0): what one of them has, the setting has. OCR A is H420. AQA is unchanged.
Everything is a line in a table of `cgos/src/sci_bio.c`; there is no `if` for a board. My Subjects, the welcome tour and the installer's list offer
AQA, Edexcel and OCR (simulator: `SIM_SUBJ=biology=ocr` or `edexcel`); the bottom line of My Subjects says that OCR is OCR A.

## What each board has

| | AQA | Edexcel | OCR A |
|---|---|---|---|
| Tools | 73 | 75 | 68 |
| New | | Calibration Line; Vitamin C, DCPIP; Tensile Strength; Fick's Law; BMI, Waist-to-Hip; Heterozygosity Index; Linked Genes; Histogram: Density; Percentage Error | Calibration Line; Genetic Diversity; Linked Genes; Histogram: Density; Percentage Error |
| Not listed | | Ejection Fraction; Consumers; How Long ATP Lasts; Three Alleles, ABO; Generations; Chi²: Table; % Uncertainty | the same, and Production, Growth Rate Constant, Correlation r |
| Index of diversity | D=N(N-1)/Σn(n-1) | the same, D=1-Σ(n/N)² as a choice | D=1-Σ(n/N)², the other as a choice |
| Water potential | ψ=ψs+ψp | ψ=P+π; over 0 is only warned about | as AQA |
| Growth constant | natural logs | k=(log₁₀Nt-log₁₀N₀)/(0.301t), T=1/k | not in the course |
| Ranks (Spearman) | the smallest is 1 | the highest is 1, 5 to 60 pairs | the highest is 1, 4 to 60 pairs |
| Levels | 0.05, 0.01, 0.001 | 0.1, 0.05, 0.01 | 10, 5, 2.5, 2, 1, 0.5 % (those that the test's table has) |

Both also have: a critical value that the question prints, up to 26 rows in the tests, null hypotheses and conclusions in the board's words, Q₁₀ from two rates without
temperatures, the time in mitosis, a haemocytometer's square and depth, biomass in the efficiency form, species richness.

## Left out, or in doubt

- Kept because the documents don't settle it: Pearson's r at Edexcel (Which Test? leads to Spearman's), pH, the calorimeter, RQ at Edexcel, SD bars at OCR.
- The mean keeps one decimal more than the data at Edexcel too: Pearson's guide has the rule "as the data" (page 6), its worked examples have one more.
- OCR's table has 0.2974 for Spearman's rs with 45 pairs at 5 %. That is a misprint: the series of AS 89 (Best and Roberts 1975) and 3x10⁹ random orders both give 0.2945
  (P=0.04998; for 0.2974 it is 0.0477). CG100+ uses 0.2945. Five more values at 2 % and 1 % (27, 28 twice, 43, 52 pairs) are up to 0.0006 beside the series; the printed ones stay.
- Edexcel's table for rs at 1 % is a little higher than the exact values from 11 pairs on. The form has a row for the value that the question prints.
- Linked genes are a form of their own, so that AQA's Genetic Cross stays as it is.

## Checked

- 298 cases, 424 with both boards, in `sci_bio_cases.py`. `v210bio_check.py` works every one out again from the definitions (SciPy for t, chi-squared and their tables; the
  exact count of all orders for Spearman up to 18 pairs, AS 89 above): 1142 of 1142. The number of figures follows the screen; the value has to agree.
- `scitest.py -b Biology` 2715 of 2715, `scitest.py` 12526 of 12526, `scitabletest`'s wrong entries put right at the boards: 324 of 324 and 281 of 281.
- `aqa-same` against main 59be89ef: 5750 comparisons, 0 different. Against sci-boards: 7093, 0 different.
- Every case and every choice with `SIM_FITLOG`: nothing cut off or overlapping in English. The new and renamed forms were looked at in Light and Dark (docs/shots/v210bio).
- All new texts are in the five languages. In French, Spanish and Portuguese a long value next to "Growth rate constant" can touch its unit.

## Sizes (bytes)

| | sci-boards | now |
|---|---|---|
| CGOS.g3a | 2016348 | 2020288 |
| CGBIO.CGP | 45096 | 54708 |

With 2.1 and #179's successor (`sci-aqa-fixes2`) merged in: core 2094276, CGBIO 55116. After the mends below: core 2094268 (2884 left), CGBIO 55548.

## After the independent check (tests/sci_bioind_cases.py)

- What P Means, Edexcel: P equal to the level is not significant (the course's guide, page 37). OCR's and AQA's stay as they were: no rule for P itself was found. A statistic equal to its critical value is significant at every board.
- A critical value given that says otherwise than the test's own P: "Check your critical value: 3.841 at 0.05" above the answers, and that P is left out. The given value still decides. Not for a difference under 1 % (a table's rounding), and not for rs, which has no P.
- Spearman's Rank and Correlation, r: a critical value over 1 is refused.
- Linked Genes: Parent 2 starts as ab/ab. Recombinants counted from another cross: "Recombinants/all needs a test cross" above the answers.
- Do SD Bars Overlap?, OCR: bars of 1 SE that don't overlap show no difference by themselves. AQA's words are the old ones still.
- The t-tests, Edexcel: the size of the effect only where the result is significant.

## Switched on (27 December, `v210chem` merged in, and `sci-boards` and `sci-aqa-chem` with it)

- The merge of `sci-boards` made before (a9b1f99a) was right, but for a variable left over in `over_this` (`id0`), taken out.
- **Forms with another name** are found by Practise and a note's link by AQA's name (REPORT-v210chem.md): Osmosis: % Change and Chi-Squared Test (both), Minute Ventilation
  (Edexcel) and Ventilation Rate (OCR), Trophic Efficiency and Lincoln Index (Edexcel), Simpson's Index (OCR).
- **Practise's questions** are written for AQA's rows and don't fit two forms: Mitotic Index (both boards: the index is a % there) and Transfer Efficiency (OCR: it starts
  with biomass). Practise doesn't offer them there (`NOT_ASKED`). At Edexcel Trophic Efficiency has its questions.
- `run.sh --public`, 24 suites at their numbers: scitest 19177 of 19179 and v200subjtest 389 of 391 (the rest need CASIO's image), scitabletest 1812, sciboardtest 289,
  v210formstest 10306, v210practest, v210notestest, latetest, noparttest, the languages, the searches and others.
- AQA against `sci-aqa-chem`: 3432 runs, 0 different in picture or text. The board changed in My Subjects while CG100+ runs: 864 times, 0 different from a fresh start.
- CGOS.g3a 2047196 (`v210chem` 2043404, `sci-boards` 2038736), CGBIO.CGP 55512, CGFORMS.CGP 44416.

## Seen at AQA, not changed

- Spearman's rs equal to the critical value (-0.88571 and 0.8857) is called "greater than (0.8857 > 0.8857)". The conclusion is right.
- Counting Cells: 5.0x10⁴ in "Cells in the original" is drawn under its unit. Which Test?: "measurements, 2 means" runs off the screen.

Not run on a calculator, nor in the emulator.
