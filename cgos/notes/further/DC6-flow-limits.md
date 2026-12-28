ref: aqa DC6, edexcel D2 3.5
boards: aqa edexcel
group: Discrete: Network Flows, edexcel D2: Flows
option: Discrete, edexcel D2
find: upper and lower capacities minimum flow restricted capacity node refine network flow aqa DC7 vertex capacity feasible
find: find the value of the cut with upper and lower capacities, explain why there is no feasible flow, a node has a restricted capacity

# Flows with Limits

## Lower and upper capacity
find: cut with lower capacities

An arc marked 3, 8 must carry **at least 3, at most 8**.
> Value of a cut = **upper** capacities out − **lower** capacities coming back
```fig 96
size 10
line 180 2 180 94 red dash
node A 70 20
node B 290 20
node C 70 76
node D 290 76
to A B "3, 8"
to C D "1, 6"
to D A "2, 5"
nodes
cap From {A, C} to {B, D}: 8 + 6 − 2 = **12**
```
! Taking lower capacities for the arcs that go forward.
+ Augment as usual, but: potential decrease = flow − **lower** capacity.

## Is there a flow at all?
find: feasible flow explain why impossible

At each vertex compare: the most that can come **in** must be at least the lower limits **out**, and the least that must come in at most what can go out.
In: 3 to 5. Out: arcs 4 to 9 and 2 to 6, so at least 6. **Impossible.**
Often a vertex settles an arc at once: in at most 6, out at least 6: every arc there is fixed.

## A vertex with a limit
find: nodes of restricted capacity split the node in two

Split N: all arcs in go to P, all arcs out leave Q, and one new arc from P to Q has the limit.
```fig 74
size 11
node N 60 36
arrow 6 14 48 32
arrow 6 58 48 40
arrow 72 32 116 14
arrow 72 40 116 58
nodes
text 60 64 "at most 12" c
arrow 136 36 162 36 thick
node P 226 36
node Q 300 36
arrow 176 14 213 32
arrow 176 58 213 40
to P Q "12"
arrow 313 32 354 14
arrow 313 40 354 58
nodes
```

## Other changes
find: pipe is closed, leak, arc added, effect on maximum flow

- **An arc closes:** its capacity is 0. Find the smallest cut again.
- **More capacity:** helps only if the arc is in **every** smallest cut. An arc that isn't full doesn't limit the flow.
- **The model:** no leaks, steady flow, capacities known and constant.

## Go on
[Largest flow](form:Maximum Flow)
[Augment](note:DC5)
