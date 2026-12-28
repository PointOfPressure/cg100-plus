ref: aqa DA1, edexcel D1 1.3, ocr 7.02a, mei AN1
group: Discrete: Graphs, edexcel D1: Algorithms and Graphs, mei Modelling with Algorithms: Networks
option: Discrete, edexcel D1, mei Modelling
find: ocr 7.02b, ocr 7.02k, ocr 7.02p, ocr 7.02r
find: graph theory language vertex edge degree trail cycle path walk connected subgraph subdivision loop multiple edge simple graph tree handshaking aqa DA6 ocr 7.02c vertices arcs nodes
find: explain what is meant by, state the definition of a tree, explain why it is impossible to draw a graph with

# Words of Graph Theory

A **graph** is a set of vertices (points) joined by edges (lines). Only what is joined to what matters, not the shape.
```fig 100
size 9
node A 40 24
node B 130 14
node C 170 70
node D 70 84
node E 250 40
node F 310 76
edge A B
edge B C
edge C D
edge D A
edge B D
edge E F
nodes
text 196 88 "B has degree 3"
text 236 14 "not connected"
```

## The words
Degree :: how many edges end at a vertex (a loop counts twice)
Walk :: go from vertex to vertex along edges
Trail :: a walk that uses no **edge** twice
Path :: a trail that visits no **vertex** twice
Cycle :: a closed path: back at its start, nothing else twice
Connected :: there is a path between every two vertices
Loop :: an edge from a vertex to itself
Multiple edges :: two or more edges between the same two vertices
Simple graph :: no loops and no multiple edges
Subgraph :: some of the vertices and edges of a graph
Subdivision :: new vertices of degree 2 put **on** edges
Tree :: connected, with no cycles
@ edexcel ocr mei
Network :: a graph with a number (weight) on each edge
Digraph :: every edge has a direction: an arrow
@ edexcel ocr
Tour :: a walk that visits every vertex and comes back
@ ocr
Indegree, outdegree :: how many arrows arrive, how many leave. All indegrees add up to all outdegrees: the number of arcs
Simply connected :: simple and connected
@ mei
Node, arc :: other words for vertex, edge. The **order** of a node is its degree
@ all

## Degrees
find: sum of the degrees, handshaking lemma, number of odd vertices is even

> Sum of the degrees = 2 × number of edges
**Why:** every edge has two ends.
So the number of **odd** vertices is always even. Degrees 3, 3, 2, 1 add up to 9: impossible.
In a **simple** graph with n vertices no degree is above n − 1.

## Trees
find: properties of a tree number of edges

A tree with n vertices has **n − 1** edges. Take one away: not connected. Add one: a cycle.
+ Connected with n − 1 edges, or no cycles with n − 1 edges: each is enough to prove a tree.

## Go on
[Check a graph](form:Properties of a Graph)
@ aqa edexcel ocr
[Eulerian?](note:DA2)
@ all
[Families of graphs](note:DA5)
