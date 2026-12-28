ref: aqa DA5, edexcel D1 1.3c, ocr 7.02d, mei AN2
group: Discrete: Graphs, edexcel D1: Algorithms and Graphs, mei Modelling with Algorithms: Networks
option: Discrete, edexcel D1, mei Modelling
find: complete graph Kn bipartite graph Km,n adjacency matrix complement of a graph number of edges ocr 7.02e 7.02f 7.02q
find: find the number of edges in K_n, draw the complement of the graph, write down the adjacency matrix

# Families of Graphs

| Graph | What | Edges |
|---|---|---|
| **Kₙ** complete | every two joined | $1/2*n(n-1)$ |
| **Kₘ,ₙ** complete bipartite | two sets; every one joined to all of the **other** set | mn |
| tree | connected, no cycles | n − 1 |
```fig 100
size 8
node A 60 14
node B 104 44
node C 88 90
node D 32 90
node E 16 44
edge A B
edge B C
edge C D
edge D E
edge E A
edge A C
edge A D
edge B D
edge B E
edge C E
nodes
node P 200 16
node Q 200 50
node R 200 84
node X 310 16
node Y 310 50
node Z 310 84
edge P X
edge P Y
edge P Z
edge Q X
edge Q Y
edge Q Z
edge R X
edge R Y
edge R Z
nodes
text 130 20 "K₅" bold
text 240 6 "K₃,₃" bold
```

## Bipartite
find: show that a graph is bipartite, two colours

The vertices split into two sets with **no edge inside a set**. Test: colour with two colours, neighbours different. It works exactly when there is no cycle of **odd** length.

## Adjacency matrix
find: adjacency matrix of a graph loops

Row i, column j: how many edges join i and j. A loop counts **2** in an undirected graph.
+ Symmetric for an undirected graph. Row total = degree.
+ 0s down the diagonal: no loops. Only 0s and 1s as well: simple.

@ aqa ocr
## Complement
find: complement of a graph

The same vertices; joined exactly when they are **not** joined in G.
> edges of G + edges of the complement = $1/2*n(n-1)$
A vertex with degree d has degree n − 1 − d in the complement.
@ all

## Go on
[Count them](form:Kn, Trees, Degrees)
@ aqa edexcel ocr
[Planar?](note:DA3)
@ all
@ aqa edexcel ocr
[Isomorphic?](note:DA7)
@ all
