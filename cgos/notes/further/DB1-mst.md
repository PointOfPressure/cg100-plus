ref: aqa DB1, edexcel D1 2.1, ocr 7.04b, mei AN5
group: Discrete: Networks, edexcel D1: Algorithms on Graphs
option: Discrete, edexcel D1, mei Modelling
find: mei AN3
find: minimum spanning tree minimum connector Kruskal's algorithm Prim's algorithm network node arc weight distance matrix cable pipe least total length aqa DB2 mei AN7 kruskals prims
find: use Prim's algorithm starting from A, state the order in which you select the edges, find the minimum total length of cable

# Minimum Spanning Tree

The cheapest way to join **all** the vertices: n − 1 edges, no cycles.
**Kruskal:** take the shortest edge anywhere, unless it makes a cycle. **Prim:** start at one vertex, take the shortest edge **out of what you have**.

## Kruskal, step by step
```fig 118
size 10
let U=1
node A 30 60
node B 130 16
node C 110 104
node D 240 30
node E 310 96
step 1
mark BC green thick
step 2
mark BC green thick
mark AC green thick
step 3
mark BC green thick
mark AC green thick
mark DE green thick
step 4
mark BC green thick
mark AC green thick
mark DE green thick
mark AB red dash
step 5
mark BC green thick
mark AC green thick
mark DE green thick
mark BD green thick
step
edge A B "4"
edge A C "2"
edge B C "1"
edge B D "5"
edge C D "8"
edge D E "2"
edge C E "10"
nodes
step 1
cap BC = 1, the shortest
step 2
cap AC = 2
step 3
cap DE = 2. It needn't touch the rest.
step 4
cap AB = 4 would close the cycle A B C: **leave it out**
step 5
cap BD = 5. Four edges for five vertices: done. Total **10**
```
+ Write the edges **in the order** you take them, and the ones you turn down.

## Prim
From A: AC 2, CB 1, BD 5, DE 2. The same tree, total 10.

## Prim on a table
find: Prim's algorithm on a matrix distance table

1. Cross out the row of the start, write 1 above its column.
2. Look **down all numbered columns** for the smallest number not crossed out. Ring it.
3. Its row is the new vertex: cross out that row, number its column.
4. Go on until every vertex has a number.
! Only looking in the newest column.

## Which one?
| Kruskal | Prim |
|---|---|
| you must look for cycles | no cycles to look for |
| pieces join up later | always one piece |
| needs the edges in order | works on a table |

## Changes
find: an extra edge must be included, a new vertex is added

An edge **must** be in: put it in first, then go on with Kruskal. One can't be used: take it out, then find the shortest edge that joins the two parts.

## Go on
[Do one](form:Minimum Spanning Tree)
@ aqa edexcel ocr
[Bounds for a tour](note:DB4)
@ all
