ref: aqa DA2, edexcel D1 1.3b, ocr 7.02g
boards: aqa edexcel ocr
group: Discrete: Graphs, edexcel D1: Algorithms and Graphs
option: Discrete, edexcel D1
find: Eulerian semi-Eulerian Hamiltonian cycle Euler trail circuit traversable odd vertices even degree Ore's theorem ocr 7.02h 7.02i
find: explain why the graph is Eulerian, is the graph semi-Eulerian, find a Hamiltonian cycle

# Eulerian, Hamiltonian

For a **connected** graph:
| | Test | Meaning |
|---|---|---|
| **Eulerian** | every degree even | uses every **edge** once, ends at the start |
| **semi-Eulerian** | exactly **2** odd vertices | the same, from one odd vertex to the other |
| **Hamiltonian** | no quick test: find one | a cycle through every **vertex** once |

## See it
```fig 112
size 9
step 1
node A 60 20
node B 180 20
node C 180 92
node D 60 92
edge A B
edge B C
edge C D
edge D A
nodes
cap Degrees 2, 2, 2, 2: **Eulerian**
step 2
node A 60 20
node B 180 20
node C 180 92
node D 60 92
edge A B
edge B C
edge C D
edge D A
mark AC red
edge A C
nodes
cap Degrees 3, 2, 3, 2: **semi-Eulerian**. Start at A, end at C: A B C D A C
step 3
node A 60 20
node B 180 20
node C 180 92
node D 60 92
edge A B
edge B C
edge C D
edge D A
mark AC red
edge A C
mark BD red
edge B D
nodes
cap Degrees 3, 3, 3, 3: **neither**. But A B C D A is Hamiltonian
```

## Marks
+ List the degrees, then the reason: "all even, and it is connected, so Eulerian".
+ For Hamiltonian write the cycle down: A B C D A.
- Mixing them up: **E**uler, **e**dges. Hamilton, vertices.
! Leaving out "connected".

## Complete graphs
find: when is Kn Eulerian

Kₙ has degree n − 1 everywhere: Eulerian when n is **odd**, Hamiltonian for n ≥ 3.
Kₘ,ₙ is Eulerian when m and n are both even, Hamiltonian when m = n ≥ 2.
@ aqa ocr

## Ore's theorem
find: Ore's theorem condition for Hamiltonian

A simple graph with n ≥ 3 vertices, where every two vertices **not** joined have degrees adding up to **n or more**, is Hamiltonian. If the test fails, nothing is proved.
@ aqa
The question states the theorem. Your part: name **every** pair that isn't joined, add the degrees, compare with n.
@ all

## Go on
[Check a graph](form:Properties of a Graph)
[Route inspection](note:DB3)
[Travelling salesperson](note:DB4)
