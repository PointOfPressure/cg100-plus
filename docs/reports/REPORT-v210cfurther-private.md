# v210cfurther-private: the notes for A-level Further Maths, checked

For 2.1. All 180 notes of `v210nfurther-private` read line by line by somebody who didn't write them, twice, as more than one in ten had something to mend. 86 notes were changed.
Only notes, their check and pictures: no code of CG100+ was changed. Nothing was tried on a real calculator.

## A better path

1. **What the calculator draws isn't always what the note says.** `notes.py check` passed three kinds of formula that came out wrong on the screen: `det(M-λI)` was drawn as M − λI, the
   limit t → ∞ lost its ∞, and `∑(O-E)^2/E` put the whole sum over E. I passed over them too, until every formula was drawn beside its source. The Further notes' `check.py` now stops at
   these; `notes.py check` should, for all subjects. (The notes on the other v210 branches were searched for them: none.)
2. **One word in common puts a tool above the right note.** OSBORNS RULE, LHOPITALS RULE and ORES THEOREM list "Trapezium Rule" or "Factor Theorem" first, as they share a word; the note that
   has **both** words is on the next screen. OSBORN alone finds it at once. HOME's search should put a note with all the words above a tool with one of them.

## Mistakes found

Booklet = the board's formula booklet. Guidance = AQA's teaching guidance.

### Wrong on the page

| Note | It said | Right | Source |
|---|---|---|---|
| SE1, FS1.6 χ² | drawn as (Σ(O − E)²)/E, with Yates too | Σ((O − E)²/E): each cell has its own E | booklets; the picture |
| C10 eigenvalues | characteristic equation drawn "M − λI = 0" | det(M − λI) = 0 | the picture |
| E1 improper | drawn "lim t →", no ∞ | the limit as t → ∞ | the picture |
| FP1.9, J2 | d² beside y/dx² | d²y/dx² | the picture |
| C7 three planes | all parallel: inconsistent unless two are the same plane | unless all three are; if two coincide and the third crosses them: a line of solutions | worked out |
| D8 inequalities | filled dots at ends that are left out | open circles | the example's < |
| FP2.4 loci | filled dots at the ends of the arc | open circles, as its text says | the note itself |
| TC1 envelope | two of the lines drawn weren't in the family y = px − p² | p = ½ and p = 1.5 | worked out |
| Mv3, Mv6 | a slope of "30°" drawn at 18° | equal scales | the picture |
| DG7 rotation | an arc of 240° without an arrow | 120° clockwise, with its arrowhead | the picture |
| NU7 | two values "agree to 4 places" | to 3 places, 0.747 | worked out |
| B11 | one side is the other × e^(±iπ/3) | only from the same corner | worked out |
| SG1 (AQA) | n − 1 has to be known | the booklet prints t with n − 1 | AQA booklet |
| DB4 | 2 × spanning tree is an upper bound | in the table of shortest distances | Edexcel D1 |
| SH1 | "look for 0.975" for all boards | AQA 0.975, Edexcel 0.025, MEI 5% (two tails) | each board's table |

### "Given" or "learn" the wrong way round

| Note | It said | Right |
|---|---|---|
| 0.3 AQA | tables of t, χ² and the normal; inverses of all six trig functions | t and χ² (z in the last row of t); only sin⁻¹, cos⁻¹, tan⁻¹ |
| 0.3 Edexcel | no page | written |
| 0.3 OCR | nothing on Additional Pure, inclusion-exclusion, the lower bound, simplex; "point to line" | added; point to line only in 2D (MEI too) |
| 0.2 | to learn: size of a × b, Var(X), derivatives of sinh and cosh, circular motion | given: the first by all four boards, the others by the boards now named there |
| C3b | 3D rotations given (Edexcel) | learn: only 2D is given |
| H2 | learn sinh and cosh (Edexcel) | sinh, cosh, tanh given; OCR, MEI: none |
| H5 | 1/(a² − x²) given (OCR, MEI) | learn, or partial fractions |
| E7, TC1 | arc length given (MEI) | the question prints it. Surface area isn't in MEI's specification |
| MB2 | restitution: learn (OCR) | given |
| MD1 | v = rω, a = rω²: learn (all) | given: Edexcel, OCR, MEI |
| SA1, SA6, SD7, SD8, SF1, FS1.7 | learn (all) | E, Var: Edexcel, OCR, MEI. U(n): OCR, MEI. Rectangular: Edexcel, OCR, in part MEI. Sums: Edexcel, OCR. Exponential: OCR. Generating functions: Edexcel |

E3, E5, F1, F2, F5, F6b, G3, H3, H6, D3, D5, D15, B8, B10, FP1.6 and FS1.3 had no mark where their board's booklet has the formula; they have now. Source: the four booklets.

### Hidden from a board that needs it, or shown to one that doesn't

| Note | Board | Now | Source |
|---|---|---|---|
| MD1 banked track, bowl and cone | AQA (banked: OCR too) | shown; bowl and cone written | guidance MD3; OCR 6.05c |
| C10 a repeated eigenvalue | AQA | shown, with an example that has a plane of eigenvectors | guidance C10, three examples |
| DA2 Ore's theorem | AQA | shown: the question states it | guidance DA2 |
| I7 two springs between walls | AQA, OCR | written | guidance I10 |
| SH1 two intervals compared | all | written | guidance SH3 |
| SD8 sums of normal variables | AQA | shown | guidance SD8 |
| SD7 rectangular distribution | MEI | shown | MEI SR19, SR22 |
| MD6 radial and tangential | OCR | shown | OCR 6.05e |
| B7 \|z − a\| = \|z − b\| | AQA | not shown: not asked for | guidance B7 |
| 5.07 sign test | MEI | not shown | MEI Statistics |
| DE5 fewest workers | Edexcel, MEI | written, two workers in 14 weeks | Edexcel D1 4.6, MEI AN9 |
| ME3 solids about the y-axis | Edexcel, OCR, MEI | written. AQA doesn't set them | guidance ME4 |
| I1 family of solution curves | Edexcel | written, with a drawing | Edexcel Core Pure 9.2 |
| DB4 short cuts | Edexcel | written | Edexcel D1 3.2 |
| DG1 sets | MEI | written | MEI XS1, XS2 |
| MD5 an elastic string | Edexcel, OCR, MEI | written | Edexcel FM2 1.2 |
| SE1 joining cells | MEI | the question does it, not the student | MEI Statistics |

### Something needed was missing

A1 the first case for a derivative · B7 the least \|z\| when O is inside the circle · B8 de Moivre by induction · B10 z ≠ 0 · C1 order and transpose · C4 lines x = k · C10 lengths are × \|λ\| ·
D15 gradient of a tangent · DD1 three variables made two, DD3 an equation as two limits (MEI) · DF5 an n × 2 game turned round · DF6 pay-offs positive, not only not negative · E1 proof that
xᵏe⁻ˣ → 0 · G1 other names of a point, negative r · H1 the range of cosech, a moved graph · I1 a substitution (AQA) · J1 when mid-ordinates are too small · J2 the question may print another
formula · MD6 u² = 4gr only just reaches the top · ME1 distances from the centre · SA1 the median when a total is exactly 0.5 · SH1 "large" is 30 or more (AQA).
Small: a stray "learn" and an f = 4 without meaning (DA3), a label under a line (DF5), a curve over the title (D10), a formula too wide (FS2.7).

## The map

Every point of the four specifications was looked for by its number. **AQA:** all there; B3 had no `find:`. **OCR:** all 298 there. **Edexcel:** D1 4.6 was missing, 9.2 and D1 3.2 in part.
**MEI:** the rectangular distribution, sets, and AL11, AL15, AL16 were missing. All written; about 60 more numbers of MEI and Edexcel now find their note.

## Looked at and right

- **Floyd's route table**: iteration k writes letter k. The writer had no paper to see it in; Edexcel's mark schemes of 2019 and 2021 do it so.
- A loop counts 2 in the adjacency matrix (guidance DA5). Classes with an E of exactly 5, and Yates' correction for 2 by 2, as each board has them.
- Quick sort's pivot for each board, independent and interfering float, MEI's orders of algorithms, lengths and marks of the papers.

## What a student types

66 searches with AQA, Edexcel, OCR or MEI chosen, in the simulator. Ten of them:

| Typed | Its note |
|---|---|
| DE MOIVRE | third row |
| ROOTS OF UNITY, INVARIANT LINE, INTEGRATING FACTOR, CONICAL PENDULUM | second row, under the type of question |
| TYPE TWO ERROR | second row |
| CRITICAL PATH | third row |
| WHEN DO I COMBINE COLUMNS | first row, at "Small expected values" |
| WHY IS THE VARIANCE DIVIDED BY N MINUS ONE | first row |
| FEWEST WORKERS (Edexcel) | first row |

Mended: BANKED TRACK found no note for AQA; HOW DO I KNOW IF A MATRIX HAS AN INVERSE wasn't near the top, now third row; HOOKES LAW gave oscillations before springs.
Not mended, as it isn't the notes: the three in "A better path", and CHI SQUARED, which has a screenful of Casio's tools and types of question before the notes.

## How it was checked

| What | How | Result |
|---|---|---|
| Form, width, links | `notes.py check`, the whole folder, each board | nothing wrong; one formula too wide, since mended and its note checked again |
| Numbers and examples | `cgos/notes/further/check.py`, SymPy | 707 facts, all right (671 before) |
| Drawings | all looked at; those I changed once more | as listed |
| Formulas | all 148 on lines of their own and 53 in the text drawn beside their source | seven notes mended |
| Calculator build | `./build.sh cgos` | 0 errors; core 2,029,844 bytes |

No test suites were run: this is content. CGNFURTH.CGP is about 237 KB (230 KB before).

**Not sure:** the notes for OCR Discrete (Y544) and MEI Modelling with Algorithms (Y433) were read against the specification only, as there were no papers of them. How AQA wants r < 0 drawn isn't
in its specification or its guidance; G2 says what the plain convention is.

**For Criftal:** nothing found. **Inbox:** no notes came. **Other repos:** no branches made. **On a real calculator:** one line in the list of things to try.

## Pictures

![χ² with each cell's own E](../shots/v210cfurther-private/chi-squared.png)
![Banked track, bowl and cone](../shots/v210cfurther-private/banked-bowl.png)
![Eigenvalues](../shots/v210cfurther-private/eigen.png)
![Family of solution curves](../shots/v210cfurther-private/solution-curves.png)
![Envelope](../shots/v210cfurther-private/envelope.png)
![In the booklet, Edexcel](../shots/v210cfurther-private/booklet-edexcel.png)
![Twelve searches](../shots/v210cfurther-private/search-aqa.png)
![Searches mended](../shots/v210cfurther-private/search-mended.png)
