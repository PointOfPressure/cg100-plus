# critdatafix: what the critic of Statistics, Financial, Recursion and Distribution found on 25 December

16 things were on the list. Each was tried again on `main` (`f632432ab`) first. **15 were still there and are mended. Number 10 had come right with
v200ux** (the help notes and Behaviour's result have the blue i) and was left alone. None was left out for want of time.

- Tests: `critdatafixtest`, 84 checks. Nearly all are played from HOME by keys; the numbers are worked out again in the test from the definitions (exact fractions).
- With the + off nothing changed: the frames against CASIO's OS pass, and three checks of the new suite play changed keys with the + off.
- **Nothing here has run on a real calculator.** What only one can show is in the maintainer's list of things to try.
- Pictures: before on the left, after on the right.

## Decide, or know

1. **Level in Question's test forms: from 0.1 up it is a percentage, under 0.1 a decimal.** So 0.5 is 0.5%, and 0.1 is 0.1%, not 10%. 0.05 is still taken as 5%,
   and the result's first line says so ("Level 0.05 is 5%"). Statistics' own tests keep CASIO's decimal Level.
2. **Dates are day, month, year unless System > Country is the US.** CASIO's own Financial has no setting for the order, only 360 or 365 days; its dialog
   (with the + off) asks the month first and stays so.
3. **A 0 in Financial counts as empty until it is typed.** Typing 0 and EXE makes it a real 0. Compound interest never insists on a regular payment.
4. **Search names Financial's cards as the cards do** (Loan Payments, Convert Rates, Cost and Profit, Days and Dates, Bonds). CASIO's names still find them.

## Wrong answers

1. **Half a penny goes up.** 1157.625 is 1157.63 on the card, in the sentence, the Working and the Graph; 0.125 is 0.13. All the cards' money goes through one rounding.
    ![](../shots/critdatafix/01-half-penny.png)
2. **Series Sum with x**: x² from 1 to 10 is 385, 3x+1 from 1 to 20 is 650. Two letters get "Term: in r alone, not r and x". "Standard results" is only
    there when they were used (not for 1/x).
    ![](../shots/critdatafix/02-series-sum.png)
3. **Recursion's Behaviour**: a slow sequence is judged by the ratio of its steps, and the limit comes from that. All six of the critic's convergent ones give their
    limit; 2u+1, u+3, 1.001u and -1.5u are still Divergent.
    ![](../shots/critdatafix/03-slow-limit.png)
4. **Discrete (Table)**: a P under 0 or over 1 is refused with the reason. A total or an area that isn't 1 is said on the first line, over E(X).
    ![](../shots/critdatafix/04-not-a-probability.png)
    ![](../shots/critdatafix/04-total-not-1.png)

## What didn't work

5. **Input Descriptions in Statistics** has a text for every row of the form that is open, in Distribution's panel. The panel is now one function that Statistics,
    Distribution's extra forms and Formula Solver share.
    ![](../shots/critdatafix/05-input-descriptions.png)
6. **ANOVA's conclusion.** The table comes first, as before, with "DOWN: conclusion" under it: H₀, H₁, F, p against the Level, reject or not, and the
    sentence; UP goes back. With two factors: A, B, and the two together. Its Assumptions say "from each group", not "Two".
    ![](../shots/critdatafix/06-anova-conclusion.png)
7. **A level of 0.5%** works in Binomial, Normal and Correlation Test: see 1 above.
    ![](../shots/critdatafix/07-level-half-percent.png)
8. **Search with A-level Maths alone**: anova, z score, p value, confidence interval, goodness of fit and chi squared lead to Statistics or Distribution; critical
    region, expected value and inverse normal to the form before a command; loan payments and convert rates to the card of that name. The 16 new rows only show for a
    word of their own, so LINE, TEST and RATE list what they did.
    ![](../shots/critdatafix/08-search-anova.png)
    ![](../shots/critdatafix/08-search-z-score.png)
9. **Financial: EXE on "? Find this"** goes on to an empty row below it. From the last row, or with the tab key, a message names the row to fill and lights it.
    ![](../shots/critdatafix/09-row-to-fill.png)

## Every day

10. Not there any more: see the top.
11. **Days and dates: Day, Month, Year**: see 2 above.
    ![](../shots/critdatafix/11-day-first.png)
12. **"Insufficient evidence at the 5% level to suggest ..."** in the 2-sample, F, χ² and ANOVA tests too, instead of "No evidence for H1".
    ![](../shots/critdatafix/12-insufficient-evidence.png)
13. **Statistics' tests say which row is wrong**: Level (all of them), and p, x and n in Binomial Test. The row is lit after the message.
    ![](../shots/critdatafix/13-level-5.png)

## Looks

14. **Σ is drawn** in Discrete (Table) and its Working.
    ![](../shots/critdatafix/14-sum-sign.png)
15. **"H1:" is under "H0:"**, the grey hints have a gap after the "=", and Statistics writes H₀ one way.
    ![](../shots/critdatafix/15-h0-h1.png)
16. **Small numbers in Binomial Test's results** are written as the other tests write them,
    and rounded: P(X≤11) for B(25, 0.7) is 0.00599399, which was cut to 5.9939E-03 and is now 5.994×10⁻³.
    ![](../shots/critdatafix/16-small-numbers.png)

## Tests that changed with it

Looked at side by side with `main`'s, then recorded: three pictures of Discrete (Table) in `homes3test` (Σ), the Ladder form, Normal Test and Binomial Test in
`v110edexceltest` (the hint's gap, H1 in line), and three of the χ² and Binomial Test results in `ux6test` (more lines under them, small numbers). `ux6test`, `dtabletest`, `leveltest`, `searchtest`, `v1fintest`, `noparttest` and five lines of `edxsearch_aqa.txt` have the new words and the
new date order. One rule was turned round on purpose: `leveltest` wanted "Evidence for H1" in the 2-sample tests, which is what number 12 takes away. No count went down.

## Left

- "t test" and "f test" in the search don't lead with the t and F tests: a single letter isn't looked at. "student" and "sample" find them.
- Confidence Interval's form has no TOOLS, so no Input Descriptions there.
- Spreadsheet's 1-Variable "No Data" for a partly filled range was not in this job and was not compared with CASIO's OS.
- The new texts are English in every language, like the others in `tools/langlist.txt`.
- No other repository was touched. No notes had come in for this job.

## For Criftal

Nothing of Edexcel's, GCSE Maths' or the sciences' was edited. Edexcel's Normal Test, Binomial Test and Ladder pictures changed with number 15.
