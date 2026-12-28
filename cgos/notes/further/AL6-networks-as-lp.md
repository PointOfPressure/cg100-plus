ref: mei AL6
boards: mei
group: Modelling with Algorithms: Linear Programming
option: Modelling
find: network problems as linear programs shortest path LP maximum flow LP longest path critical path matching allocation transportation integer LP ILP solver output spreadsheet mei AL17 AL18 AN4 AN13 AL5
find: formulate as a linear program the problem of finding the shortest path, interpret the output from the solver, explain the constraint

# Networks as LPs

One variable for each arc. In a path problem it is **1** if the arc is used, **0** if not.
```fig 100
size 10
node S 24 50
node A 150 16
node B 150 84
node T 276 50
to S A "3"
to S B "5"
to A B "1"
to A T "7"
to B T "4"
nodes
```
**Shortest path S to T:** minimise 3SA + 5SB + AB + 7AT + 4BT
| Constraint | Says |
|---|---|
| SA + SB = 1 | one arc leaves S |
| SA − AB − AT = 0 | A: in = out |
| SB + AB − BT = 0 | B: in = out |
| AT + BT = 1 | one arc reaches T |

Answer: SA, AB and BT are 1, the rest 0: length **8**.

## The six types
find: which LP for which problem

| Problem | Objective | Constraints |
|---|---|---|
| shortest path | **min** Σ length × arc | as above |
| longest path (critical path) | **max** the same | as above, each arc ≤ 1 |
| maximum flow | **max** flow out of S | in = out at every node; arc ≤ capacity |
| matching | **max** the sum of all pairs | each person ≤ 1, each task ≤ 1 |
| allocation | **min** Σ cost × pair | each row = 1, each column = 1 |
| transportation | **min** Σ cost × units | each row = supply, each column = demand |

An undirected arc needs **two** variables: AB and BA.

## Maximum flow
The same network with the numbers as capacities: maximise SA + SB
1. In = out: $SA-AB-AT=0$ and $SB+AB-BT=0$
2. SA ≤ 3, SB ≤ 5, AB ≤ 1, AT ≤ 7, BT ≤ 4

Answer: SA = 3, AT = 3, SB = 4, BT = 4: flow **7**. Cut SA, BT: 3 + 4 = 7, so it is maximal.

## Longest path
Directed arcs, maximise 3SA + 5SB + AB + 7AT + 4BT: SA, AT, length **10**. For a critical path the arcs are activities, the lengths durations.

## Allocation, transportation
find: allocation problem LP transportation problem LP matching

A1 = 1 if A gets job 1. Minimise 5A1 + 2A2 + … with
- each person: A1 + A2 + A3 = 1
- each job: A1 + B1 + C1 = 1

Transportation: A1 = the **number** of units from A to 1. The right sides are the supplies and the demands.
! Only half of the constraints: every row **and** every column.

## Read a solver's output
find: interpret spreadsheet solver output

1. Variables with value 0: not used. Say what the others mean in the problem.
2. Objective value: length, cost or flow, with its unit.
3. A constraint with **slack 0** is binding: more of it could help. Slack > 0: some is left over.
4. A value like 2.5 where only whole numbers make sense: solve again as an **integer** LP. Don't just round.
"Infeasible": no point fits all constraints.
+ Hand methods are for small networks. For large ones a computer solves the LP.

## Go on
[LP by graph](note:DD1)
[Simplex](note:DD3)
[Shortest path by hand](note:D1 2.2)
[Maximum flow](note:DC5)
