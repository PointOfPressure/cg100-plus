# critcalcfix: what the critic of Calculate found on 25 December

21 things were on the list. Each was tried again on `main` (`d0af7a197`) first. **19 were still there and are mended. 2 had come right with
v200ux** (numbers 11 and 12) and only got a test. None was left out because it didn't show.

- Tests: `critcalcfixtest`, 56 checks, each played from HOME by keys; 16 of the answers in it are also worked out by SymPy (`--sympy`).
- With the + off nothing changed: the frames against CASIO's OS pass, and three checks of the new suite play the changed keys with the + off.
- **Nothing here has run on a real calculator.** What only one can show is in the maintainer's list of things to try.
- Pictures: before on the left, after on the right.

## Decide, or know

1. **"Calculus: x in radians" is back under a typed integral, when its limits have no π in them.** An earlier job (NOV3FIX2) took the line away from
   typed commands. The critic showed what that costs: `integrate(cos(x),x,0,30)` said sin(30) with Deg in the bar and -0.988 after FORMAT. Now the answer
   is the decimal, the line says why, and the Working says the same. With π in the limits the answer is exact and there is no line.
2. **The letters (a), (b) … are gone from an answer list when one is missing.** Many forms skip a letter when a part has no answer. The blue headings
   under it keep theirs.
3. **A row that is too wide is now drawn whole in the small letters.** Only rows that are a name and a number. A critical region
   (`CR: x̄≤173.55 or x̄≥1▷`) is still cut.

## Wrong answers and false lines

1. **x inside and outside sin, cos or tan.** The Working solved sin x = 0. Now it says "No exact method: found numerically". x sin x = 0 keeps its method.
   ![](../shots/critcalcfix/1-x-in-and-out-of-sin.png)
2. **binomial(: the third number is the highest power**, everywhere: (1+2x)⁻² to 3 ends in -32x³, (1+x)⁵ to 2 stops at 10x². Question's form asks for
   a number of terms and still gives that many.
   ![](../shots/critcalcfix/2-binomial-highest-power.png)
3. **Integrals of sin and cos in Degree**: see 1 above.
   ![](../shots/critcalcfix/3-integral-in-degree.png)
4. **solve(x^(2=9))** is a Syntax ERROR, "= can't be inside a power", with the cursor at the =. √(x+6=4) without a command is CASIO's own and stays.
   ![](../shots/critcalcfix/4-equals-in-a-power.png)
5. **partfrac( with a common number in a bracket**, 1/((2x+2)(x+3)) and 3/((2x-4)(3x-4)). Question's form does them too; it keeps the bracket as it was
   given (1/(2(2x+2))), which is right but not the shortest.
   ![](../shots/critcalcfix/5-partfrac-common-number.png)
6. **x/(2x+4)³ and x/(3x+6)³** are integrated.
   ![](../shots/critcalcfix/6-integral.png)
7. **Stationary points of y = 5**: "Horizontal Line", dy/dx is 0 for every x. In statpts( and in Question.
   ![](../shots/critcalcfix/7-flat-line.png)
8. **Differential equations**: "Separate: ∫ y dy = ∫ x dx", not "Y=x". Also ± before e^C, which was drawn as nothing.
   ![](../shots/critcalcfix/8-differential-equation-working.png)
9. **3 sin x + 4 cos x = 2** has the R sin(x+α) method, line by line, in trigsolve(, solve( and Question.
   ![](../shots/critcalcfix/9-r-sin-method.png)

## Didn't work

10. **A typed closing bracket** steps over the one a CG100+ command brought, for every command. sin( is as before.
    ![](../shots/critcalcfix/10-closing-bracket.png)
11. **SETTINGS EXP (Old Calculations)**: works on `main` since v200ux. Test added.
12. **Show Working with nothing to show**: says "No working for this answer" since v200ux. Test added.
13. **SHIFT BACK after EXE** brings the old line, its answer and those of the lines under it back; SHIFT OK changes it again. The Help says so.
    ![](../shots/critcalcfix/13-shift-back-after-exe.png)

## Method marks

14. **A quadratic goes to the end**: the formula with the numbers in it, then both roots; "x = 2 or x = 3" after the brackets; "no real roots" when the
    discriminant is below 0.
    ![](../shots/critcalcfix/14-quadratic-to-the-end.png)
15. **Simultaneous equations by elimination, line by line**, in simult( and in Equation > Simultaneous (2 and 3 unknowns), which had no Working.
    ![](../shots/critcalcfix/15-simult.png)
    ![](../shots/critcalcfix/15-equation-simultaneous.png)
16. **"a root lies between 1 and 2"**, with the numbers, in signchange( and in Locate a Root.
    ![](../shots/critcalcfix/16-a-root-lies-between.png)

## Small looks

17. **"Displacement=150 m"**, whole.
    ![](../shots/critcalcfix/17-whole-number.png)
18. **Letters without a gap, or none.**
    ![](../shots/critcalcfix/18-letters.png)
19. **The reason starts under the title**, not under the icon, and wraps inside the box.
    ![](../shots/critcalcfix/19-reason-under-title.png)
20. **nproof(**: n²+n = n(n+1).
    ![](../shots/critcalcfix/20-proof-line.png)
21. **y stays small** in every Working opened from Calculate, and on the First Order, Second Order and Two Equations screens. There the constants A, B, C
    are capitals on every row: a cos x drawn small and close reads as arccos. The names of points (Point A) and Sampling's N are capitals as before.
    ![](../shots/critcalcfix/21-small-y.png)

## Screens recorded again

They were looked at side by side with `main`'s, then recorded: `lettertest`, `homes3test`, `ux2test`, `ux9test`, `v110edexceltest`, `v101indextest`, 17 sequences of
`opt1test`, and the Working lines in `cqtest`, `worktest` and `v101worktest`. Looking found three faults of this job that are mended: N drawn as n in Sampling, Point A as
"Point a", the lines L and M as l and m.

## Left

- "= can't be inside a power" is only for powers. An = left inside a root or a fraction in solve( is not explained yet.
- ± is still drawn as nothing in some rows of the Further forms (`x_aqafm2.h`, `x_fmopts2.h`) and one of the formula list (`x_formula.c`): the wrong
  character code, a change of a few bytes each.
- solve(2sin(x)cos(x)=1): the roots are right, the Working solves sin x = √2/2 and then says found numerically.
- "Solve with Y for N, x for T" (Form a DE, Solve It) keeps its capitals: N and T are capitals there.
- The critic's other notes were not in this job.

## For Criftal

`v110edexceltest`'s picture of Normal Test: Mean and four Edexcel screens in `lettertest` changed with 17 and 18. Nothing of Edexcel's was edited.
