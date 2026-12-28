ref: aqa DA3, edexcel D1 1.4, ocr 7.02l
boards: aqa edexcel ocr
group: Discrete: Graphs, edexcel D1: Algorithms and Graphs
option: Discrete, edexcel D1
find: ocr 7.02o
find: planar graph Euler's formula v - e + f = 2 faces regions Kuratowski's theorem K5 K3,3 subdivision not planar aqa DA4 ocr 7.02m 7.02n
find: show that the graph is planar by redrawing it, use Kuratowski's theorem to show that the graph is not planar

# Planar Graphs

**Planar:** it **can** be drawn with no edges crossing.
@ aqa ocr
For a connected planar graph:
$$v-e+f=2$$ learn
f counts the faces, **also the outside one**.
@ all
```fig 112
size 9
step 1
node A 60 16
node B 170 16
node C 170 84
node D 60 84
edge A B
edge B C
edge C D
edge D A
edge A C
edge B D
nodes
cap K₄ with a crossing. Is it planar?
step 2
node A 60 16
node B 170 16
node C 170 84
node D 60 84
edge A B
edge B C
edge C D
edge D A
edge A C
curve 170 16 232 26 226 92 140 104 60 84
nodes
text 270 40 "4 vertices,"
text 270 56 "6 edges"
cap BD goes round the outside: **planar**.
```

@ aqa ocr
## Use the formula
K₄ above has 3 faces inside and the outside one: 4 − 6 + 4 = 2.
12 edges, 7 faces, connected and planar: v = 2 + 12 − 7 = **7**.

## Too many edges?
find: prove that K5 is not planar, inequality e ≤ 3v - 6

Simple, connected, planar, v ≥ 3: every face has at least 3 edges, each edge has 2 sides, so 3f ≤ 2e. With the formula: **e ≤ 3v − 6**.
- K₅: v = 5, e = 10 > 9: **not planar**.
- No triangles (bipartite): 4f ≤ 2e, **e ≤ 2v − 4**. K₃,₃: 9 > 8: not planar.
- e ≤ 3v − 6 does not prove that a graph **is** planar.

@ edexcel
## The planarity algorithm
find: planarity algorithm Hamiltonian cycle inside outside, use the planarity algorithm to determine whether the graph is planar

1. Find a **Hamiltonian cycle** (all vertices once). Draw it as a polygon.
2. List the edges left over.
3. Take one: **inside** (I). Every edge that crosses it: **outside** (O). Every edge that crosses those: I, and so on.
4. Edges with the same letter never cross: **planar**. Two of them cross: **not planar**.
```fig 134
size 8
step 1
node A 80 18
node B 122 42
node C 122 90
node D 80 114
node E 38 90
node F 38 42
edge A B thick
edge B C thick
edge C D thick
edge D E thick
edge E F thick
edge F A thick
edge A C blue
edge B D
edge B F
edge A E
edge D F
nodes
text 180 34 "Cycle A B C D E F" bold
text 180 54 "Left: AC, BD, BF, AE, DF"
cap The Hamiltonian cycle as a polygon, the other edges inside
step 2
node A 80 18
node B 122 42
node C 122 90
node D 80 114
node E 38 90
node F 38 42
edge A B thick
edge B C thick
edge C D thick
edge D E thick
edge E F thick
edge F A thick
edge A C blue
edge A E blue
curve 122 42 109 11 80 2 51 11 38 42 red
curve 122 42 142 68 135 98 113 119 80 114 red
curve 38 42 18 68 25 98 47 119 80 114 red
nodes
text 180 34 "Inside: AC, AE" blue bold
text 180 54 "Outside: BD, BF, DF" red bold
cap No two edges cross: **planar**
```
AC is I. It crosses BD and BF: both O. BF crosses AE: I. AE crosses DF: O.
Not planar: in K₃,₃ with the cycle A X B Y C Z the edges AY, XC and BZ all cross each other. Two letters aren't enough for three.
+ Give the list of edges with I and O: that is the working.
- The algorithm needs a Hamiltonian cycle. Without one it can't be used.
@ aqa ocr

## Kuratowski's theorem
find: Kuratowski K5 K3,3 subgraph subdivision

> A graph is planar **if and only if** it has no subgraph that is a subdivision of K₅ or K₃,₃.
**To show not planar:** 
1. Leave out edges, if needed.
2. Vertices of degree 2 on the way just count as points on an edge.
3. Name the two sets of three (K₃,₃), or the five (K₅), and say "a subdivision of".
**To show planar:** draw it without crossings.
+ K₅ needs five vertices of degree 4 or more, K₃,₃ six of degree 3 or more. Look at the degrees first.

@ ocr

## Contraction, thickness
find: contraction of an edge (AB) thickness of a graph

**Contract** the edge AB: A and B become one vertex (AB), with all edges of both.
**Thickness:** the least number of **planar** graphs on the same vertices that together have all the edges.
- planar: thickness 1
- K₅: not planar, so at least 2. Draw 9 of its 10 edges without crossing, the last one in a second graph: **2**.
@ all

## Go on
@ aqa ocr
[Formula](form:Euler's Formula, v-e+f=2)
[K₅ and K₃,₃](note:DA5)
@ all
