# v210cmaths-private: the maths notes, checked

For 2.1. The branch is not merged by the chain. It stands on v210nmaths-private, which wrote the notes.

**In one line:** all 94 notes were read three times against the specifications, both formula booklets, mark schemes and both large data sets. **41 of them had something wrong, unclear, missing its board or badly drawn: more than four in ten, and all of it is mended.** Of 195 worked results only one was wrong, a limit that was rounded too early; one mean of the car data was wrong too. Nothing was run on a real calculator.

![Six drawings before and after](../shots/v210cmaths-private/before-after.png)

## How it was checked

| What | Against | Result |
|---|---|---|
| every line, three times | AQA 7357 specification 1.3 and teaching guidance 3.2, Edexcel 9MA0 specification issue 4 | the lists below |
| 195 worked results | a script of this job's own (SymPy, exact sums) | 0 differ now, 1 limit did |
| "given" and "learn" | AQA's booklet (June 2025) and Edexcel's (July 2017), both read for this | 5 notes mended |
| the car data | AQA's file, 3827 rows counted again | 1 mean wrong |
| the weather data | Edexcel's file, all 16 mean temperatures | all right; 1 sentence wrong |
| wording | AQA mark schemes 2018 to 2025, by the words of the notes (sampling, conclusions, stretches, binomial assumptions) | 1 piece of advice added |
| every screen | 112 pictures looked at, the changed drawings again | 14 drawings mended |
| the notes' own check | all 94, both boards | nothing wrong; 23 remarks that a short answer is longer than a screen |

The third reading still found small things in five notes (B8, D1, F3, K1, M3) that the first two had missed, so another pair of eyes would not be wasted.

## Mistakes: facts, numbers and words

| Note | It said | Right is | Source |
|---|---|---|---|
| 0.4 Large data set, AQA | mean mass of the 2002 cars 1279 kg | **1376 kg**. 92 cars have the mass 0, which is a gap; the note itself said to leave them out | the data file |
| 0.4, Edexcel | further north is cooler | not so: Camborne is the furthest south and is cooler than Heathrow | the data file |
| 0.3 Formulas | little of what Edexcel's booklet has more | change of base, aˣ = e^(x ln a), sums of sines and cosines, derivatives and integrals with kx, Sₓₓ, IQR and tables are in it; ∫f'/f and vector suvat are not | Edexcel's booklet |
| 0.1 Command words | one rule for rounding in mechanics | AQA as many figures as g; Edexcel 2 or 3 with g = 9.8 | AQA's guidance, Pearson's marking FAQ |
| 0.2 Signs | ℚ: fractions p/q | q not 0; ∵, ∉, ⊆, ⊂, ∅, n(A) and the universal set were missing | both specifications' lists of signs |
| B2 Surds | a root that is not a whole number | nor a fraction: √(1/4) is no surd | definition |
| B3 Quadratics | eˣ is never negative | always above 0, or eˣ = 0 would pass | maths |
| B7 Graphs | quartics for Edexcel only | for both | the content both boards share says polynomials |
| C2 Circles | "if angle C is 90°, AB is a diameter" | only with A, B and C on the circle | maths |
| F2, F7 | the link "Differential equations" went to H8 | H7 | the notes |
| F5 Change of base | not marked as given, a bare underscore in it | given, Edexcel | Edexcel's booklet |
| G1 First principles | the chord is the tangent "when h gets to 0" | as h → 0: the mark needs the limit | AQA mark schemes |
| G2 Derivatives | tan kx is given | AQA prints tan x, the k is the chain rule. Edexcel prints it with k, and sec, cosec, cot too | both booklets |
| H2 Integrals | nothing on ∫f'/f for Edexcel | not in its booklet: learn | Edexcel's booklet |
| K1 Sampling | every 17th of 350 for a sample of 20 | and stop at 20: some starts give 21 | counted |
| L4 Outliers | 5.4 ± 3.38: 2.02 to 8.78 | **2.03 to 8.77**: the SD had been rounded first | worked out |
| M3 Assumptions | "larger than 0.09", from nowhere | she misses with 0.3, so 0.3² | the example |
| D1 Binomial | (q + p)ⁿ without saying what q is | q = 1 − p | definition |
| Q3 Constant acceleration | all formulas given | Edexcel gives the five without vectors only | both booklets |
| R1 Forces | tension along the string | or a bar: a tow bar can pull | R4's own example, a car with a trailer |
| Q5, R2, R4, R5, R6, S1 | 3 or 4 figures with g = 9.8 for AQA (T = 36.75 N, S = 261 N) | 2 for AQA; the 3 figures stay for Edexcel | AQA's guidance |

## Mistakes: drawings and how formulas look

| Note | It showed | Now |
|---|---|---|
| C1 | a perpendicular bisector that isn't at a right angle | equal scales |
| C2 | A, B, C in the words, no letters in the drawing | letters |
| B8, F3 | mirror images in a line y = x that isn't at 45° | equal scales |
| E1 | the unit circle without its circle | the circle; and ab × sin C instead of "absin" |
| E3 | axes without the sign for degrees | 180° |
| D5 | S = a/(1 − r), its ∞ missing | S∞ |
| G1 | a tangent that cuts beside its point, a chord that misses it | both through (1, 0.9) |
| H1 | ∫3x² − 2 dx without brackets | ∫(3x² − 2) dx |
| I3 | trapezia that can't be told from the curve | two strips, the difference is plain |
| J1 | x, y, z the left-handed way round | right-handed |
| J2, J5 | an arc of 126.9° that misses its arrow, a P on the lines | mended |
| L1 | the outlier 45 in the wrong place on the scale | at 45 |
| L3 | a bare underscore in σ of y | words |
| N1 | nCxpˣ run together | nCx × pˣ |
| Q2 | a table cut off at the edge | fits |
| R2, R4 | a name on an arrow; a string above its pulley | mended |

## Added, because the specification or mark schemes ask for it

The derivative of an integral (H1), turning point against stationary point (G3), a sequence made with sin (D2), reading a log graph from a table (F6), what divergence looks like and marking x₁, x₂, x₃ (I2), "moderate" (L2), classes of ages (L1), a resistance that depends on v (R5), μ at least F/R (R6), a rectangle's centre and left = right (S1), the acceleration −g **j** (Q5), and which assumptions of a binomial earn marks: the same chance and independent trials, not a fixed number that the question gives (N1).

**The map:** no whole point of either specification was missing.

**Left out:** which tail Edexcel wants when a critical region should be "as close as possible" to 2.5%. No source for a rule was found; the notes use "at most".

## Twenty questions a student would type

On HOME in the simulator, 16 as AQA and 4 as Edexcel. This job wrote them and mended the search after the first try:

- **The right note is the first note for all 20.** For 17 it is on the first screen. For "turning points", "point of inflection" and "change of base" CG100+'s own tools fill that screen and the note is some rows down.
- One found nothing at first: **"prove root two is irrational"**. The word "is" was at fault. The notes' index leaves it out, but the search still counted it as a rare word that was missing. It could hide a note for any question with "is" in it, in every subject. Mended in `cgos/src/notes.c` ("is" and "but"), with two checks in `v210notestest`, one of which compares the two lists of words.
- "what does show that mean" still finds the note on outliers first: nothing is left of it but "mean". "show that", "command words" and "what does hence mean" find the right one.
- The line under a note's name could come from the other board's part. It did for the large data set (Edexcel saw cars). Mended in the note.

![The search](../shots/v210cmaths-private/search.png)

## What was run

- **Built** for the calculator, 0 errors. No warning in the file that changed. CGNMATHS.CGP, made by `tools/notes.py build`, is 128,020 bytes.
- **Suites:** v210notestest 120 of 120 (118 before, the baseline went up), v210notesemutest 9 of 9, v200notefindtest 48, searchtest 692, homesearchtest 48, v110searchtest 368, edxsearchtest 1376, v200subjsearchtest 287, v200uxsearchtest 21, v200langtexttest 161, latetest 2473: all at their baseline.
- v210notesemutest failed on this branch at first, 8 of 9: since there are maths notes, its simulator listed two subjects and its calculator one. The test has physics alone on both sides now.
- **Not run:** the other suites that `run.sh --touched` names because `notes.c` changed. The job was content, without full runs. They have to run before this is merged.
- **Not run on a real calculator:** anything. One line is in the list of things to try there.

## Notes to this job, other repositories

No inbox note came. No branch in another repository. The two open points of the job before are settled: Edexcel's booklet was found on Pearson's site and read, and "2 or 3 figures" is in its marking guidance.

## For Criftal

Nothing found.
