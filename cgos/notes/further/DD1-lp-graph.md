ref: aqa DD1, edexcel D1 5.1, ocr 7.06a, mei AL1
group: Discrete: Linear Programming, edexcel D1: Linear Programming
option: Discrete, edexcel D1, mei Modelling
find: mei AL2 AL7 AL8 AL9 AL10
find: ocr 7.06b
find: linear programming formulate constraints objective function decision variables feasible region objective line vertex method maximise minimise profit integer solution optimal aqa DD2 edexcel D1 5.2 ocr 7.06d
find: formulate the problem as a linear programming problem, use a graphical method to find the optimal, at least at most twice as many

# Linear Programming

Make something largest or smallest while inequalities hold. The best point is at a **vertex** of the feasible region.
```fig 136
slider K 6 0 24 1 "3x + 2y ="
view 30 6 190 126 0 8 0 7
poly 0 0 5 0 3 4 0 5 fill:blue
axes "x" "y"
tick x 5 "5"
tick y 5 "5"
line 1.5 7 5 0 blue
line 0 5 8 2.333 blue
plot (K-3*x)/2 0 8 red thick
dot 3 4 3
view
text 210 30 "2x + y ≤ 10"
text 210 46 "x + 3y ≤ 15"
text 210 62 "x, y ≥ 0"
text 210 84 "The last point the red"
text 210 98 "line leaves: (3, 4)"
text 210 114 "P = 17" bold
```

## Formulate
find: write down the constraints, define the variables

1. **Let x be the number of …** (with units).
2. Objective: maximise P or minimise C, with its formula
3. Each limit: an inequality with **whole-number** coefficients.
4. x ≥ 0, y ≥ 0. Whole numbers? Say so.

| Words | Inequality |
|---|---|
| at most 20 in all | x + y ≤ 20 |
| at least twice as many x as y | x ≥ 2y |
| at most 40% are x | x ≤ 0.4(x + y), so 3x ≤ 2y |
| x : y at least 3 : 2 | 2x ≥ 3y |

- "Twice as many x as y": x = 2y, not 2x = y. Test it with numbers.

## Solve with a graph
1. Draw the lines, shade what is **not** allowed. Mark the region R.
2. **Vertices:** work out P at each. Or **objective line:** draw one, slide it parallel, take the last point.
3. Vertices exactly: simultaneous equations.
4. Answer in the words of the question.

| Vertex | P = 3x + 2y |
|---|---|
| (0, 0) | 0 |
| (5, 0) | 15 |
| **(3, 4)** | **17** |
| (0, 5) | 10 |

+ Show the vertices **or** one objective line: without either the method isn't seen.
Objective parallel to an edge: every point of that edge is best.

## Change the profit
find: effect of changing a coefficient in the objective, range of values for which the vertex stays optimal, ocr 7.06c ocr 7.06e

P = ax + 2y instead: for which a is (3, 4) still best? The objective line must stay **between** the two edges that meet there.
1. Edges: 2x + y = 10 has gradient −2; x + 3y = 15 has gradient $-1/3$
2. The objective line has gradient $-a/2$:
$$-2≤-a/2≤-1/3$$
3. Times −2, the signs turn round:
**$$2/3≤a≤4$$**
Beyond 4: (5, 0). Below $2/3$: (0, 5).
Or compare with the neighbours: 3a + 8 ≥ 5a and 3a + 8 ≥ 10.

## Whole numbers
find: integer solutions

If the best vertex isn't whole, try whole points near it **inside** the region. Rounding can leave the region.

@ mei
## Three variables, one equation
find: mei AL11, reduce a 3-D linear program to two variables

x + y + z = 10: put z = 10 − x − y into the objective and all limits. z ≥ 0 becomes x + y ≤ 10. Two variables are left: draw it.
@ all

**Why the profit may be wrong:** not everything made is sold, prices and times change, some of it is spoilt.
@ ocr

## Branch and bound
find: branch-and-bound integer programming ocr 7.06f

1. Solve without the whole-number rule. That P is an upper bound.
2. A variable isn't whole, say x = 2.4: two problems, one with x ≤ 2, one with x ≥ 3.
3. Solve each. Stop a branch when it is whole, has no solution, or its P is not better than the best whole one so far.
@ all

## Go on
[Solve one](form:Graphical Method)
[More variables: simplex](note:DD3)
