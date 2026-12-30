# REPORT v210wrong: the wrong answers of the night of 29 December

The nightly search asked 3,393,472 questions and called 222 answers wrong, for 62 causes. **All 62 are right now**, and so is everything else found that was wrong for the same reasons.
58 of the 62 were CG100+'s fault, 4 the checker's (one of them both). Both are mended.

## The hunt again

Four hunts here, each with three seeds nobody had used, with the kinds of the night's wrong answers and five new kinds. The mends of each hunt were made before the next.

| hunt | questions | called wrong | what they were |
|---|---|---|---|
| 1 | 842,400 | 151 | 122 from my own first version (the 0 of tan²(3x) = 0 between −π and π, corners of \|..\|), the rest the full store (e⁴ written as 1, in 2.0.2 too) and two faults of the checker |
| 2 | 842,400 | 1,199 | 1,198 one new line of my Working ("−1=0", now "−1≠0"), 1 root where the line has no value: it led to the class "a side has no value" |
| 3 | 896,400 | 4 | all four the checker's: (4−x)/(4−x) has no value at x=4, and SymPy had cancelled it before it was asked |
| 4 | 396,000 | **0** | only the kinds the last mend touches: equations, trig, radians, inequalities, inequalities that repeat |

Hunt 3 by kind (equation and trig from hunt 4 are the same picture):

| kind | asked | right | no answer | can't be judged | wrong |
|---|---|---|---|---|---|
| equation | 108,000 | 106,770 | 424 | 806 | 0 |
| trig | 108,000 | 107,336 | 0 | 664 | 0 |
| radians | 54,000 | 53,189 | 402 | 409 | 0 |
| radians, hunt 4 | 54,000 | 53,859 | 0 | 141 | 0 |
| area | 54,000 | 53,464 | 0 | 536 | 0 |
| tangent | 54,000 | 48,529 | 33 | 5,438 | 0 |
| inequality | 72,000 | 71,974 | 1 | 21 | 4, the checker's |
| inequality, hunt 4 | 72,000 | 71,975 | 1 | 24 | 0 |
| complex | 54,000 | 54,000 | 0 | 0 | 0 |
| graph | 72,000 | 72,000 | 0 | 0 | 0 |
| definite | 90,000 | 70,202 | 8,980 | 10,818 | 0 |
| poles | 54,000 | 49,485 | 0 | 4,515 | 0 |
| modulus | 54,000 | 54,000 | 0 | 0 | 0 |
| waves | 54,000 | 54,000 | 0 | 0 | 0 |
| holes | 54,000 | 54,000 | 0 | 0 | 0 |
| domains | 14,400 | 14,396 | 4 | 0 | 0 |

"No answer" is an error message instead of an answer. "Can't be judged" is not "right": mostly functions with no value in the range asked, or a root so flat that no decimals can settle it.
The 402 of radians were tan²(3x) = 2 and the like: honest, but 2.0.2 gave zeros there and an A-level question deserves its roots. They are all answered now.

**Nothing here was run on a real calculator.** The maths was checked with SymPy and mpmath, CASIO's own answers were read off the real OS in the emulator.

There was no inbox note for this job. No branches were made in other repositories.

## A better path

Four structures were wrong, not just their numbers:

- **A sign was read from one value, and "about 0" meant "smaller than 0.000000001".** Both guess. There is now one place that works out a value together with how much of it is rounding (`cas_eval_err`, `cas_sign_at`,
  `cas_sign_between` in cas.c), and it can answer "can't tell". Roots, areas, inequalities and integrals ask it. New code should too, not `fabs(v) < 1e-9`.
- **Solve a Question > Functions had its own search for domain and range**, though the CAS has an exact one (`fnrange`). The form uses that now. The old search is left for trig, and what it finds is held against 600 values: if one disagrees it
  says "The range can't be found".
- **A line lost its domain as it was read.** The CAS tidies while it reads: x²/x is x before anything looks at it. So nothing after that could know that 0 isn't allowed. The parts of the line that can lack a value (a bottom, ln, an even root, tan)
  and that the tidied line doesn't show any more are kept now (`cas_typed_gaps`), and solve(, trigsolve(, inequalities, stationary points, the range and the Functions form hold their answers against them. The Working says which value is
  left out and why. Forms with an equation of their own can ask `cas_typed_roots`; most of them don't yet.
- **When the CAS ran out of room, what it wrote could be false.** Writing an expression makes numbers too, and with the store full each of them came out as 0: e⁴ under a fraction bar was written as e⁰ = 1, with no message. Writing has room of
  its own now and gives all of it back, a Working line made after the store filled up isn't written, and a form says "Memory ERROR" rather than show an answer made then. What is left to do: the store is still emptied only by hand
  (`cas_keep`), so a long form can say Memory ERROR where it needn't.

## What was wrong, class by class

"2.0.2 too" means the released version gives the same wrong answer. "New" means it came in after 2.0.2.

| class | causes of the night | example | it said | right | in 2.0.2? |
|---|---|---|---|---|---|
| sinh and cosh cancel | 1, 5 | sinh x + cosh x = −1 | x = −37.44 | No Solution | 2.0.2 too |
| a trig root that only touches | 3, 4, 11–15, 17, 20–22, 31 | sin²x + 2cos x = 2, 0° to 720° | 0, 359.998, 719.998 | 0, 360, 720 | 2.0.2 too |
| area with a repeated root | 6–9 | y = x³+2x²+x from −2 to 1 | 3/4 | 25/12 | 2.0.2 too |
| \|f\| against its own −f | 18, 24–30, 57–59 | \|2x−1\| > 2x−1 | All Real Numbers | x < 1/2 | 2.0.2 too |
| powers of small complex numbers | 23, 32–51 | \|((1+3i)/((6+6i)(−6+2i)))⁵\| | 0 | 7.104×10⁻⁷ | 2.0.2 too |
| a Working line without its × or √ | 60–62 | tanh x sin x at x=0 | "0+01²" | "0+0×1²" | 2.0.2 too |
| the same, 1⁴ and √1 | 10, 16, 19 | x⁴ ln x at x=1 | a line that isn't true | "1³+4×0×1³ = 1" | New |
| e^x and powers in a graph | 55, 56 | (e^x−2sinh x)… at x=180 | a small number wrong in its first figures | 0 to every figure it can have | 56: 2.0.2 too, 55: new |
| the checker | 2, 52, 53, 54 (part of 55, 56) | sinh x = cosh x | "No Solution" was called wrong | No Solution is right | – |

## Also wrong for the same reasons

These the night did not ask. All were found by looking for the same fault in everything that uses the code, or by the new kinds of question.

| what | example | it said | now | in 2.0.2? |
|---|---|---|---|---|
| equations true on a stretch | \|x−2\| = 2−x | Math ERROR | x ≤ 2 | 2.0.2 too |
| the same as inequalities | \|x−1\| ≤ 1−x | No Solution | x ≤ 1 | 2.0.2 too |
| inequalities that repeat | 3+2sin(πx/6) ≥ 5 | No Solution | x = 3, x = 15 | 2.0.2 too |
| | sin(πx) > 0 | 0 ≤ x < 1, 2 < x < 3 | 0 < x < 1, 2 < x < 3 | 2.0.2 too |
| domain | 1/(x−100) | all real x | x ≠ 100 | 2.0.2 too |
| | 1/(9x²−6x+1) | all real x | x ≠ 1/3 | 2.0.2 too |
| range | (x−100)²+3 | all real values | f(x) ≥ 3 | 2.0.2 too |
| | x⁴−0.0002x² | f(x) ≥ 0 | f(x) ≥ −1×10⁻⁸ | 2.0.2 too |
| area with \|x\| | \|x\|−1 from −2 to 2 | no area note | area 2 | 2.0.2 too |
| ∫ over a pole, as a number | the ∫ template, 1/(x−1) from 0 to 3 | −0.6120597735 | Diverges, and where | 2.0.2 too |
| the tangent when the CAS is full | y = e^(2x)/tan⁻¹x at x = −2 | y = −x/(5×1 tan⁻¹(2)²)−… | y = −x/(5e⁴tan⁻¹(2)²)−… | 2.0.2 too |
| a root where a side has no value | x²/x = 0 | x = 0 | No Solution | 2.0.2 too |
| | e^(ln x) = −3 | x = −3 | No Solution | 2.0.2 too |
| | (x²−4)/(x−2) = 4 | x = 2.00000002 | No Solution | 2.0.2 too |
| | x²/x ≥ 0 | x ≥ 0 | x > 0 | 2.0.2 too |
| | the domain of (√x)² | all real x | x ≥ 0 | 2.0.2 too |
| twelve roots and more | tan²(3x) = 2, 0 to 2π | (tan⁻¹√2)/3, then 0/3 eleven times | all twelve, exact | 2.0.2 too |
| several \|..\| in one equation | \|x²−4x+3\|+\|−x\|−\|−3x+6\| = 0 | −1, 1.354248689, 3.000000018 | −1, 4−√7, 3 | 2.0.2 too |
| | \|x+4\|−\|3x+4\| = 3 | Math ERROR | No Solution | 2.0.2 too |
| ∫ with an end that has no value | ln x from 0 to 1 | Math ERROR | −1 | 2.0.2 too |

An equation with several |..| shows its method now: where the insides are 0, then each part by its own line.

![Several |..| in one equation, and in French](../shots/v210wrong/modulus.png)

Three places had the same fault and no wrong answer was found for them; they are mended as well: the sign of s between two times (motion), of r between two angles (polar curves), of the root in an arc length. In Further Mechanics the
range of e or of a mass is checked at many values, and it says "The range can't be found" where they disagree.

![2.0.2 and now: domain and range](../shots/v210wrong/domain.png)

## The user's request: ∫ 1/x² from −1 to 1

It says "Diverges: 1/x² is not defined at x=0", in the ∫ template, in integrate( and in the forms, in all six languages. A place where the function is only undefined but the integral has a value (1/√x from 0) still gets its value.

![2.0.2 and now](../shots/v210wrong/pole.png)

![2.0.2 gave a number](../shots/v210wrong/template.png)

![In French](../shots/v210wrong/pole-fr.png)

With + off nothing of this shows: CASIO's OS gives its numbers and so does CG100+. With + off only the small complex numbers changed, because the real OS doesn't round them to 0: 12 lines typed into the real OS in the
emulator give the same answers now (7 of them did not before).

## How it was checked

- `v210wrongtest.py`, new: 194 checks. The night's 62 questions as they were (`night29dec.txt`), judged by the night's own checker, then each class above with answers worked out by hand. 2.0.2 passes 70 of the first 190.
- The night has five new kinds of question: `poles`, `modulus`, `waves` (inequalities that repeat), `domains` (domain and range) and `holes` (part of what was typed cancels). Of 120 questions of `holes`, 2.0.2 gets 71 wrong.
- Expected files changed because the answer got better, each line read: cqtest (3 answers and a last digit), v101worktest (sin 2x = 1 is exact in both roots, it was "Found numerically: x = 225"), wronganstest (15 lines wanted "undefined", it says
  "Diverges" now).
- Trig Solve, sin 2x = cos x, in the emulator: 1,346 ms, 1,351 before this job. The new check of each root cost 25 ms; the search for a root went on halving after no number was left between its ends, and stops there now (16,000 questions: the same answers).
- costtest: 598 keys, none slower. An ∫ with a bottom, a root or a ln in it takes about half again as much work as before in the simulator's count, for the search for poles; x², e^x, sin x aren't searched.
- The calculator build has no errors, the core is 1.22 MB.

## What it still doesn't do

- √(5x+7)−√(x−1) = 1 and a few like it: "Math ERROR". No wrong answer, but no roots either.
- An ∫ whose function has no value on a whole stretch (√x from −1 to 1): Math ERROR, without the place.
- The real OS rewrites √2÷2i as √2÷(2i) after EXE; CG100+ leaves it as typed. The answer is the same. It was so before.

## For Criftal

Nothing of Edexcel's, GCSE's or science was changed. Two places in `x_ecalc.inc` have the pattern that was wrong elsewhere; no wrong answer was found for either:

- `e_roots()`: exact roots come from everywhere, but roots found by sign changes only from −60 to 60, and not those that only touch 0. `cas_solve_numeric` and `cas_sure_root` do both.
- `piece()`: reads the sign of the difference at 200 places and treats anything under 10⁻⁹ as 0. `cas_sign_between` knows what is rounding.

Edexcel's Area Between gets the "Diverges" line too, as it uses the same integral.
