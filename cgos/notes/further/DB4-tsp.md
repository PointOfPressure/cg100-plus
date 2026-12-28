ref: aqa DB4, edexcel D1 3.2, ocr 7.04c
boards: aqa edexcel ocr
group: Discrete: Networks, edexcel D1: Route Inspection, TSP
option: Discrete, edexcel D1
find: travelling salesperson problem salesman upper bound lower bound nearest neighbour algorithm tour visit every vertex deleted vertex aqa DB5 ocr 7.04d TSP
find: use the nearest neighbour algorithm to find an upper bound, by deleting vertex A find a lower bound

# Travelling Salesperson

The shortest tour through **every vertex** and back. There is no quick exact way, so find two bounds:
> greatest lower bound ≤ shortest tour ≤ smallest upper bound

## Upper bound: nearest neighbour
find: nearest neighbour method, short cuts, twice the minimum spanning tree

1. From the start go to the **nearest** vertex not yet visited.
2. Go on until all are visited.
3. **Go back to the start.**
4. Try other starts. The **smallest** total is the best upper bound.
! Forgetting the way back.
Another upper bound: 2 × the minimum spanning tree of the table of shortest distances. You walk every edge of the tree there and back.
@ edexcel
**Short cuts** make it better: go straight to a vertex instead of walking back over the tree. In the example below the tree is A B C D, 15, so 30. From D straight to A, 7: 15 + 7 = **22**.
@ all

## Lower bound: delete a vertex
find: lower bound by deleting a vertex minimum spanning tree

1. Leave out one vertex with its edges.
2. Minimum spanning tree of the rest.
3. Add the **two shortest** edges from that vertex.
4. Do it for other vertices. The **largest** is the best lower bound.

## Worked example
| | A | B | C | D |
|---|---|---|---|---|
| A | – | 5 | 8 | 7 |
| B | 5 | – | 6 | 9 |
| C | 8 | 6 | – | 4 |
| D | 7 | 9 | 4 | – |

**Upper**, from A: A B 5, B C 6, C D 4, D A 7: **22**
**Lower**, without A: tree CD 4, BC 6 = 10; from A 5 + 7 = 12: **22**
Both 22: the tour A B C D A is **the shortest**.
+ If lower < upper write 20 ≤ T ≤ 24, say. A tour of the length of the lower bound is optimal.
+ If the two shortest edges and the tree make a tour, the lower bound is the answer.

## Real networks
find: complete network of shortest distances, triangle inequality, classical practical problem

If not every pair is joined, first make a table of **shortest distances** (over other vertices if need be). Give the tour in the end with the vertices really passed.

## Improve a tour
find: tour improvement swap

Swap two neighbours in the tour if that makes it shorter.

## Go on
[Do one](form:Travelling Salesperson)
[Spanning trees](note:DB1)
[Every edge instead](note:DB3)
