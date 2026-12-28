ref: aqa C7, edexcel 3.7, ocr 4.03r, mei Pv5
group: Matrices
find: mei Pv4
find: ocr 4.03s, ocr 4.03t
find: simultaneous equations three unknowns three planes sheaf prism parallel consistent inconsistent unique solution no solutions infinitely many solutions
find: aqa C8 interpret geometrically, how are the planes arranged, find the value of k for which the equations have no unique solution

# Three Equations, Three Planes

Write the equations as $M*vec(x)=vec(b)$. If det M ≠ 0, $vec(x)=M^(-1)*vec(b)$: the planes meet at **one point**. If det M = 0 there is no single answer: a line of points, or none.

## Solve with the inverse
find: solve using inverse matrix

Solve
$$x+y+z=6$$
$$2x-y+z=3$$
$$x+2y-z=2$$
1. $[[1,1,1],[2,-1,1],[1,2,-1]]*[[x],[y],[z]]=[[6],[3],[2]]$
2. det = 7, so there is one solution.
3. $M^(-1)=1/7*[[-1,3,2],[3,-2,1],[5,-1,-3]]$
4. Multiply:
**$$col(x,y,z)=M^(-1)*vec(b)=col(1,2,3)$$**
+ Put them back into one of the equations.

## The arrangements
find: diagram sheaf of planes, triangular prism, three planes meet in a line

The planes seen from the end, each one a line:
```fig 112
step 1
poly 60 90 160 90 200 50 100 50 fill:blue blue
line 130 12 130 104 red thick
line 80 100 190 30 green thick
dot 130 68 5
cap **One point.** det M ≠ 0. Consistent, one solution.
step 2
line 80 58 280 58 blue thick
line 110 12 250 104 red thick
line 110 104 250 12 green thick
dot 180 58 5
cap **Sheaf:** all through one line. det M = 0, consistent, infinitely many solutions.
step 3
line 70 92 290 92 blue thick
line 100 108 200 8 red thick
line 160 8 260 108 green thick
cap **Triangular prism:** they meet in pairs, in three parallel lines. det M = 0, inconsistent, no solutions.
step 4
line 70 30 290 30 blue thick
line 70 80 290 80 red thick
line 130 108 230 6 green thick
cap **Two parallel** planes cut by the third. Two normals are multiples. Inconsistent. (If those two are the same plane: a line of solutions.)
step 5
line 70 24 290 24 blue thick
line 70 56 290 56 red thick
line 70 88 290 88 green thick
cap **All parallel.** All normals are multiples. Inconsistent, unless all three are the same plane.
```

## Which one is it?
find: how to decide between a sheaf and a prism, eliminate a variable

1. det M ≠ 0: a point. Stop.
2. det M = 0: look at the normals (the coefficients). Any two multiples of each other? Those planes are parallel.
3. None parallel: eliminate one letter twice, to get two equations in the same two letters.
4. The two agree (0 = 0): **sheaf**. They clash (0 = 5): **prism**.
+ Use the words **consistent** (there are solutions) and **inconsistent** (none).

## Go on
[Work one out](solve:Further: Three Planes)
[Inverses](note:C6)
