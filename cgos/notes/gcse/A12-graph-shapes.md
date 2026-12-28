ref: A12
group: A: Algebra
find: graph shapes recognise graphs linear quadratic cubic reciprocal exponential y=1/x y=x^3 y=2^x asymptote match the graph
find: which graph shows, sketch the graph of y = 1/x, sketch y = 2^x, write down the letter of the graph

# Shapes of Graphs

```fig 172
text 6 74 "y = x²" l bold
text 126 20 "y = x³" l bold
text 250 14 "y = −x²" l bold
view 15 14 105 80 -3 3 -2 6
axes "" ""
plot x^2 -2.4 2.4 blue thick
view 135 14 225 80 -3 3 -6 6
axes "" ""
plot x^3 -1.8 1.8 blue thick
view 255 10 345 80 -3 3 -6 2
axes "" ""
plot 0-x^2 -2.4 2.4 blue thick
view
text 6 104 "y = 1/x" l bold
text 126 104 "y = 2ˣ" l bold
text 312 104 "y = 0.5ˣ" l bold
view 15 102 105 168 -4 4 -4 4
axes "" ""
plot 1/x -4 -0.2 blue thick
plot 1/x 0.2 4 blue thick
view 135 102 225 168 -3 3 -1 7
axes "" ""
plot 2^x blue thick
view 255 102 345 168 -3 3 -1 7
axes "" ""
plot 0.5^x blue thick
```

## How to tell
find: highest power, equation of the graph

| Equation | Shape |
|---|---|
| y = 3x − 1 | straight line |
| y = x² ... | U, or ∩ with −x² |
| y = x³ ... | S shape: up, or down with −x³ |
| $y=k/x$ | two branches, never touch the axes |
| $y=k^x", k > 1"$ | grows faster and faster |
| $y=k^x", 0 < k < 1"$ | falls towards 0 |

## Exponential: y = kˣ
find: exponential graph find a and b, y = ab^x passes through, never touches the x-axis

- Always through **(0, 1)**, because $k^0=1$.
- Always above the x-axis, gets close, never touches.
> $y=ab^x$ goes through (0, 5) and (2, 45).
1. x = 0: a = **5**
2. x = 2: $45=5b^2$, so $b^2=9$ and **b = 3** (b is positive)
! A graph of $k^x$ through (0, 0), or ending on the x-axis.

## Reciprocal: y = 1/x
x can't be 0. In $y=k/x$ with k > 0 the branches are top right and bottom left; with k < 0, such as $y=-1/x$, top left and bottom right.

## Cubic
Crosses the x-axis up to three times. (x − 1)(x + 2)(x − 3) crosses at 1, −2 and 3; y-axis at (−1)(2)(−3) = 6.

## Plot from a table
find: complete the table of values, draw the graph

Put negative x in brackets: x = −2 in $x^3-3x$ is $(-2)^3-3(-2)=-2$. Join with one smooth curve.

## Go on
[Graph Shapes](form:Graph Shapes)
[Graphs of sin, cos, tan](note:A12b)
[Letters from Points](form:Letters from Points)
