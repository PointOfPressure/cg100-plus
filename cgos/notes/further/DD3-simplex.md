ref: aqa DD3, edexcel D1 5.3, ocr 7.07a, mei AL5
group: Discrete: Linear Programming, edexcel D1: Linear Programming
option: Discrete, edexcel D1, mei Modelling
find: mei AL3 AL4 AL12 AL13 AL14 AL15 AL16
find: ocr 7.07d, ocr 7.07e, ocr 7.07f
find: simplex algorithm tableau slack variable pivot iteration optimal theta values ratio test basic variable aqa DD4 ocr 7.07b 7.07c maximise minimise simplecks
find: complete the initial simplex tableau, perform one iteration of the simplex algorithm, explain why the tableau is optimal

# Simplex Algorithm

For linear programming with any number of variables. Every step goes to a better vertex. **Optimal when the P row has no negative number.**

## Set up
find: slack variables initial tableau

Maximise P = 3x + 2y with 2x + y ≤ 10, x + 3y ≤ 15, x, y ≥ 0.
1. A **slack variable** for each ≤: 2x + y + r = 10, x + 3y + s = 15, r, s ≥ 0
2. Everything to one side: P − 3x − 2y = 0

| P | x | y | r | s | Value |
|---|---|---|---|---|---|
| 1 | **−3** | −2 | 0 | 0 | 0 |
| 0 | **[2]** | 1 | 1 | 0 | 10 |
| 0 | 1 | 3 | 0 | 1 | 15 |

! P row without the minus signs.

## One iteration
find: perform an iteration, pivot, ratio test

1. **Column:** most negative in the P row: x.
2. **Row:** value ÷ number in that column, positive numbers only: $10/2=5$ and $15/1=15$. The **smallest** wins: pivot 2.
3. Divide the pivot row by the pivot.
4. Take multiples of it from **all** other rows (P row too), so the rest of the column is 0.

| P | x | y | r | s | Value |
|---|---|---|---|---|---|
| 1 | 0 | $-1/2$ | $3/2$ | 0 | 15 |
| 0 | 1 | $1/2$ | $1/2$ | 0 | 5 |
| 0 | 0 | $[5/2]$ | $-1/2$ | 1 | 10 |

P = 15 at (5, 0). There is still a $-1/2$: go on. $5÷1/2=10$ and $10÷5/2=4$: the last row.
| P | x | y | r | s | Value |
|---|---|---|---|---|---|
| 1 | 0 | 0 | 1.4 | 0.2 | **17** |
| 0 | 1 | 0 | 0.6 | −0.2 | **3** |
| 0 | 0 | 1 | −0.2 | 0.4 | **4** |

P = 17, x = 3, y = 4, and r and s are 0.
+ Write the row operations beside the rows: R1 + 3R2.

## Read a tableau
find: interpret a simplex tableau, basic variables

- Column with a single 1 and 0s: **basic**, its value is at the end of that row. All others are **0**.
- Not optimal: "there is a negative number in the objective row".
- Slack > 0: that much is left over. Slack = 0: that limit is used up.
- Last P row: P + 1.4r + 0.2s = 17. r, s ≥ 0, so P can't be above 17.

@ ocr mei
## Why it works
find: basic feasible solution, non-basic variable, edges of the polygon, geometric interpretation of the simplex iteration

A **basic feasible solution** is a vertex: non-basic variables are 0, basic ones ≥ 0. One iteration goes along an **edge** to the next vertex: here (0, 0) → (5, 0) → (3, 4).
- Pivot column: the variable that will grow from 0. The most negative number: P grows fastest per unit.
- Smallest ratio: the limit that is reached first. A larger one would make another variable negative.
- Multiples of the pivot row: only equations added to equations, so the solutions stay the same.
@ all

## Minimise
find: minimise with the simplex algorithm

Minimise C: **maximise P = −C**. At the end C = −P.
A variable that needn't start at 0 (x ≥ 5): put x = X + 5, so X ≥ 0.
@ edexcel mei

## Limits with ≥
find: two-stage simplex big-M method surplus artificial variable edexcel D1 5.4

x + y ≥ 6 becomes x + y − s + a = 6: s a **surplus**, a an **artificial** variable, both ≥ 0.
- **Two-stage:** first make I = −(a₁ + a₂ + …) as large as possible. If it reaches 0, drop the a columns and go on with P. If not, no point is allowed.
@ edexcel
- **Big-M:** maximise P − M(a₁ + a₂ + …), M a very large number. Write the a's with the other letters first.
@ mei
- **An equation** x + y = 6: write it as two limits, x + y ≤ 6 and x + y ≥ 6.
- **A variable that may be negative:** x = u − v with u, v ≥ 0.
@ all

## Go on
[Do it](form:Simplex Algorithm)
[What a tableau says](form:Read a Tableau)
[With a graph](note:DD1)
@ aqa edexcel ocr
[Games](note:DF6)
@ all
