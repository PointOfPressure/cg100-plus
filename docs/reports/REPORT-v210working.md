# Show Working as maths (v210working, for 2.1)

**What you see now**

1. A Working is laid out as a teacher writes it: the question in the middle at the top ("Integrate", then the integral with its limits), numbered steps with a short name in blue, u, v, du/dx and dv/dx in a table, and the answer in a shaded band.
2. All of it is in the notes' maths letters: real fractions, dv/dx as a fraction, italic letters, upright sin and ln. No command names, no "x1", no "+ -", no "uv - ∫v(du/dx)dx=" in one long line.
3. Many methods that were one word now have their steps: x² + 1 over x⁴, 1/(x²-4), √(4-x²), xˣ, limits, surds, polynomial division, series.

**What is still weak**

- Nothing was run on a real calculator. Everything here is the simulator, the builds and the emulator.
- Opening a Working takes 60 to 90 ms in the emulator, it was 9 to 22: the maths letters are unpacked first. The limit was 300 ms.
- DOWN in a Working is about as quick as before (7 to 14 ms, it was 8 to 12), but not on every press: some are 2 to 3 ms slower. UP is 11 to 17 ms, it was 10 to 11.
- The formula pages (Formulae, Must Know) and Distribution's notes are laid out by the same view, so they are slower too: they open in 75 to 120 ms (38 to 52 before) and DOWN there takes 13 to 15 ms (10 to 13 before).
- **`costtest` is one short of its baseline: 597 of 598.** Opening Distribution > When to Use It costs 1.43 M instructions, the file allows 1.25 M. I didn't raise the entry, because cost there may only go down. It is yours to decide: accept it, or keep those notes in the old letters.
- Result tabs (Solve a Question, sciences) are still Casio's forms with the maths in the new letters. A line can be cut at their foot, as in every form.
- Some lines are right but not how a teacher would put it: tan(3x) in an answer is not simplified further, 1/(x²√…) is a "Standard result", an area writes "F(b)-F(a)=", and Simultaneous says "Line 1 = 5x+3y=15".
- You asked for x² sin x by parts in about two screens. It takes three (four with limits): two rounds by parts, each with its table, don't fit in less at this letter size.
- In Dutch the step's name "abc-formule" has a long dash, as a minus.
- A list of seven fractions, and in large letters a long bracket with limits, are wider than the screen: LEFT and RIGHT slide them, with an arrow at the side.

![methods, before and after](../shots/v210working/method-1-integrals-1.png)

In every picture the left half is `main`, the right half this branch, at the calculator's own size.

## How a step is kept

Chosen: a row stays an `expr_t`, the 2D maths every app already passes around, and gets two more fields. `step` is its kind: a named step, a table of u, v, du/dx, dv/dx, a line "= ...", words, or the answer. `lab` says how many of its items are the name. The reason is the rule's number or its "Why?" text.

Why not a new record type: every caller, the Clipboard list and "Why?" already take these rows, and there are eleven sorts of caller. With a kind on the row they all go through one view (`cgos/src/workview.c`) without being rewritten.

The CAS writes the kinds itself (`cas_step`, `cas_let`, `cas_work`). A row from a caller that gives none gets one in one place, `work_kind()`, so no row is drawn without. docs/ARCHITECTURE.md, "A Working", has the details.

## Item by item

| wanted | was | now | checked by |
|---|---|---|---|
| 1 typeset maths | Casio's letters in one line | the notes' letters; units, names and formulas upright (CO₂, kJ mol⁻¹); with Smooth Text off Casio's letters in the same layout | looked at: dark, OLED, three text sizes, Lowercase Letters on and off, six languages |
| 2 the question | integrate(x²sin(x),x,0,π) | Integrate, Differentiate, Solve, ... and the maths | no command name in any row, v210workviewtest |
| 3 numbered steps | a list of lines | a name on its own line, its lines under it; x² sin x by parts is three screens, between 0 and π four | pictures |
| 4 table | four lines | two columns, first row shaded | v210workingtest |
| 5 tidy lines | "-∫(-2xcos(x))dx" | signs taken out, a whole number inside the integral, x⁻³ without brackets, ln\|x\| without brackets | v210workinglines |
| 6 reach the answer | often stopped before it | a last step Simplify, Factorise or + c when the form differs; four roots are said once | v210workinglines |
| 7 real methods | see below | see below | v210workinglines, v210worksweep |
| 8 the answer | a line like the others | shaded, with a bar at its left | pictures |
| 9 scrolling | fractions cut in half | maths is there whole or not at all; a line of words slides in; DOWN moves two lines of words or one of maths; a blue triangle says there is more; long lines break at = + - first; a step's name is not left alone at the foot | v210workviewtest, v200edgestest |
| 10 Why? and Clipboard | | both kept; the new steps have their own reason in six languages | v210whytest, 1,266 |
| 11 every caller | | below | pictures |

The rule in grey at the right of a step's name (∫u dv = uv - ∫v du) is an idea seen in DeltaCE; no code was taken.

## The methods, and what they lacked

229 questions were put to both builds, before the last 15 on powers were added. On average a Working had 4.6 lines, now 6.8.

| method | before | now |
|---|---|---|
| By parts, once, twice, the integral that comes back | u, v and one line; "By parts twice" and the answer | each round has its table and the line it gives; for eˣ sin x the integral I is collected |
| Substitution | the integral in u | the integral in u with its new limits, integrated, u put back |
| Partial fractions | the result | A and B set up, multiplied by the bottom, x chosen, then each term; "Put u = 0" when the letter is u |
| 1/(x²-1), 1/(x²-4) | "Standard integral" | partial fractions, 12 lines |
| √(4-x²), √(x²+9), √(3+2x-x²) | "Standard integral" | x = 2 sin u (or sinh, cosh), the identity, u put back, 13 to 17 lines |
| sin², cos², tan², sin³ | the result of the identity | the identity itself, then the integral |
| powers: 4/x³, 2/x+√x | "Standard result" or straight to the end | written as 4x⁻³ first |
| (x²+1)/x⁴, (x+1)/√x | partial fractions with zeros; "Expand the brackets" | Split the fraction, powers, each term |
| Product, quotient, chain | formula with the values, not worked out | table, formula, values, simplified |
| 1/((x+1)(x+2)) | "Standard result" | quotient rule |
| 3/(2x+1)², 5/sin x | "Standard result" | chain rule |
| xˣ, x^sin x | "Standard result" | ln of both sides, differentiated, made the subject |
| tan, sec, cosec, cot | the result | as fractions, by the quotient rule |
| Rationalise | the conjugate named | the product over the product, then its value |
| Limits 0/0 | none | factorise, cancel, the value |
| Polynomial division | quotient and remainder | each round |
| Log laws, series, sums, ODEs | the result | the law or the coefficients, then the values |
| Quadratics, linear equations, inequalities, trig, simultaneous, expand, factor | already step by step | the same steps in the new form |
| Matrices, determinants, inverses, Laplace (cw_steps.c) | already step by step | the same steps in the new form |

Left as "Standard ..." on purpose: what the AQA booklet gives or a student knows by heart (1/x, sin x, sec² x, tan x, 1/(a²+x²), aˣ, Σr²).

Pictures: [integrals](../shots/v210working/method-1-integrals-1.png), [more integrals](../shots/v210working/method-2-integrals-2.png), [derivatives](../shots/v210working/method-3-derivatives.png), [equations](../shots/v210working/method-4-equations.png), [algebra](../shots/v210working/method-5-algebra.png), [powers](../shots/v210working/method-6-powers.png).

## Every place that shows a Working

| place | picture |
|---|---|
| Calculate | the method pictures above |
| Equation, Documents, Catalog tools, Solver, Graph&Table (a point, Solve) | [1](../shots/v210working/place-1.png) |
| Graph&Table (Tangent Line), Solve a Question (Working, Result), Formulas (Working, Result), Free Body Diagram | [2](../shots/v210working/place-2.png) |
| Distribution, Statistics, Financial, Differential Equations, Sciences, Chemistry | [3](../shots/v210working/place-3.png) |
| Practise, the Database's formula pages; Unit Circle is as it was | [4](../shots/v210working/place-4.png) |

## Checks

- `v210workinglines`, 249 checks: 244 questions over every method. Each line is worked out as numbers and has to equal the one before, the last one the shown answer; none of item 5's untidy forms. The other five checks: in each of the other five languages every Working has the same rows as in English, a step is a step and the answer is there once. It found 49 that didn't (a quadratic in Dutch had no numbered step, "x=1 or x=4" stood under "x=1 of x=4"); all are mended.
- `v210workingtest`: the 47 Workings written out by hand. Lines changed there were each read again; the file says which kinds and why.
- `v210workviewtest`, new, 76: pages up and down at three text sizes and with Casio's letters, maths cut at the foot, a name left alone, one language on a line, units upright, two answers as "1, 2" or "x = a or x = b" instead of (a, b), a moved page the same as one drawn whole, a full heap.
- The CAS's answers did not change. In `cqtest` only the Working's lines did.
- With the + off every page is as before: the frames against the real OS were not touched.
- Recorded pictures of other suites that show a Working were looked at, then recorded again.

## Cost

Emulator, ms from the key to the finished screen, `main` then this branch:

| | open | DOWN |
|---|---|---|
| x² sin x by parts, 0 to π | 18 → 83 | 8-11 → 9-14 |
| an identity | 22 → 90 | 11-12 → 7-10 |
| a quadratic | 9 → 63 | 6.4 → nothing is drawn when the page can't move |

A page that scrolls is moved and only what comes in is drawn. SIM_MOVECHECK=1 compares each moved page with the same page drawn whole: 8,495 pages in five looks, none different.

Two causes of slowness outside the page were found on the way. Every solve opened the 300 KB graph part for one small function, which is in the core now. And a page of notes looked every word up in one long list of maths names; a sentence of nothing but words is now laid out in one look, checked against the long way for 296,230 screens.

Raised in `v103perftest.txt` and `v210perftest.txt`, each with its reason in the file: Trig Solve's TOOLS (181 → 231), Question solver's NEXTTAB (190 → 241), Practise's Working, Slope Field's EXE, Formulae, Must Know, the statistics notes. Documents' BACK is there too (165 → 185): that is CASIO's OS writing the file.

201 openings leave the memory as `main` does. One Working takes 25 to 30 KB while it is open (18 to 24 before). With no room for that it says "Not enough memory" and Calculate goes on. A form that is short of memory (under 256 KB) keeps Casio's letters.

The core is 1,252,040 bytes (1,222,876 before; the limit is 2,097,152).

## A crash found on the way

The last full run found that the calculator could start again from nothing (the language screen): Projectile, Empirical Formula, Python, then a digit in a Biology form. The fault is not in the Working. Each part of CG100+ (the files *.CGP) has one page of addresses behind it for itself, but the linker gave that page to the next part when the part has no variables of its own. With both open one of them had the other's page: Python and the sciences, Biology and Chemistry, Physics and GCSE Maths, the letters' parts. `main` has the same layout; these keys don't bring it out there, because less is open at once.

Mended in `lib/cg100.cmake` (and `lib/coldlink.py`, which reads what it writes). The linker now stops with "part sci begins in the pages of pyplus" if it happens again; the old layout was tried and is refused. `partscachetest`, which walks through all the parts: 28 of 53 before, 53 of 53 now. `lib/` is shared with cg100-sdk: the same change belongs there.

## Notes from the inbox

There were none.

## For Criftal

Nothing in their parts was changed. Their result tabs get the new letters through the shared view.
