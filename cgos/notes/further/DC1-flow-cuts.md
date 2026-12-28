ref: aqa DC1, edexcel D2 3.1, mei AN10
boards: aqa edexcel mei
group: Discrete: Network Flows, edexcel D2: Flows, mei Modelling with Algorithms: Networks
option: Discrete, edexcel D2, mei Modelling
find: network flows directed arcs capacity cut value of a cut maximum flow minimum cut theorem source sink saturated aqa DC2 DC3 mei AN11 AN12 pipes litres per second
find: find the value of the cut {S, A} {B, T}, prove that the flow is maximum, explain what the cut shows

# Flows and Cuts

Each arc has a **capacity**: the most that can flow along it, one way.
**Cut:** the vertices in two sets, one with the source S, one with the sink T.
> Value of a cut = capacities of the arcs **from S's side to T's side**
> Largest flow = smallest cut

```fig 122
size 10
step 1
line 96 4 96 116 red dash
step 2
line 250 4 250 116 red dash
step 3
line 100 6 170 50 260 58 268 114 red dash
step
node S 36 60
node A 170 18
node B 170 102
node T 320 60
to S A "10"
to S B "8"
to A B "3"
to A T "7"
to B T "9"
nodes
step 1
cap Cut {S} {A, B, T}: 10 + 8 = **18**
step 2
cap Cut {S, A, B} {T}: 7 + 9 = **16**, the smallest
step 3
cap Cut {S, B} {A, T}: 10 + 9 = **19**. A to B goes the wrong way: **0**
```
! Adding an arc that goes back from T's side to S's side. It counts 0.

## The four cuts
| S's side | Value |
|---|---|
| S | 10 + 8 = 18 |
| S, A | 8 + 3 + 7 = 18 |
| S, B | 10 + 9 = 19 |
| S, A, B | 7 + 9 = **16** |

n vertices between S and T: $2^n$ cuts.

## What a flow must do
find: feasible flow conservation

- On each arc: not above its capacity.
- At each vertex except S and T: **in = out**.
- Value of the flow: all out of S, and also all into T.
**Saturated** arc: flow = capacity.

## Prove that a flow is the largest
find: prove that the flow found is the maximum flow, max-flow min-cut theorem

1. Find a flow: here 16.
2. Find a cut of the **same** value: {S, A, B} {T} = 16.
3. "By the maximum flow–minimum cut theorem the flow is maximal."
+ Name both sets, and the value. The arcs of that cut are all saturated, those going back carry nothing.
One cut of 18 only shows: the largest flow is **18 or less**.

## Go on
[Value of a cut](form:Value of a Cut)
[Largest flow](form:Maximum Flow)
[Make a flow larger](note:DC5)
