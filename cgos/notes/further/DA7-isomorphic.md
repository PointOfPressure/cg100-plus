ref: aqa DA7, edexcel D1 1.3d, ocr 7.02j
boards: aqa edexcel ocr
group: Discrete: Graphs, edexcel D1: Algorithms and Graphs
option: Discrete, edexcel D1
find: isomorphic graphs isomorphism same graph drawn differently correspondence between vertices isomorfic
find: explain why the graphs are not isomorphic, show that the two graphs are isomorphic

# Isomorphic Graphs

Two graphs are **isomorphic** if one is the other with the vertices renamed or moved: same connections.
```fig 100
size 9
node A 30 20
node B 120 20
node C 120 84
node D 30 84
edge A B
edge B C
edge C D
edge D A
edge A C
nodes
node P 220 50
node Q 270 16
node R 330 50
node S 270 84
edge P Q
edge Q R
edge R S
edge S P
edge Q S
nodes
text 174 50 "≅" c bold
```

## Show that they are
1. Write the degrees of both. Match the vertices with special degrees first.
2. Give the pairs: A → Q, C → S, B → P, D → R.
3. Check **every** edge: AB → QP, BC → PS, CD → SR, DA → RQ, AC → QS. All there.
+ The marks are for the full list of pairs and the check.

## Show that they are not
Find **one** thing that differs:
- number of vertices or edges
- the list of degrees
- which degrees are neighbours: "in G the two vertices of degree 3 are joined, in H they are not"
- triangles, or the lengths of the cycles
! "They look different." That proves nothing.
- The same degrees don't prove that they **are** isomorphic.

## Go on
[Compare two graphs](form:Isomorphic Graphs)
[The words](note:DA1)
