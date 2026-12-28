ref: A11
group: A: Algebra
find: quadratic graph parabola roots intercept turning point vertex minimum maximum line of symmetry complete the square completing the square
find: write in the form (x+a)^2+b, write down the coordinates of the turning point, sketch the graph of y = x^2, estimate the roots from the graph

# Quadratic Graphs

$$y=(x+a)^2+b$$ learn
**Turning point (−a, b)**. Change the sign of a, not of b.
> $x^2-6x+5$
1. Half of −6 is −3: $(x-3)^2$
2. Take away $(-3)^2=9$: $(x-3)^2-9+5$
3. **$(x-3)^2-4$**, so the turning point is **(3, −4)**

## Names on the graph
find: roots, y-intercept, line of symmetry, minimum point

```fig 146
view 30 8 200 140 -1.5 7 -5.5 7
axes "x" "y"
plot x^2-6*x+5 -0.3 6.3 blue thick
dot 1 0 4 red
dot 5 0 4 red
dot 3 -4 4 green
dot 0 5 4 purple
line 3 -5 3 6.5 dash grey
view
label 250 24 63 28 "y-intercept: x = 0" l
label 250 52 162 80 "roots: y = 0" l
label 250 104 122 122 "turning point" l
label 250 130 122 134 "line of symmetry" l
```
Halfway between the roots is the line of symmetry: $(1+5)/2=3$, so x = 3.

## Sketch one
find: sketch the curve showing where it crosses the axes

1. Shape: + x² like a U, − x² like an ∩.
2. y-axis: put x = 0.
3. x-axis: factorise and solve, y = 0.
4. Turning point: complete the square, or halfway between the roots.
+ Write the numbers at the crossings and the turning point.
! Straight lines between the points, or a flat bottom.

## A number in front of x²
find: complete the square 2x^2, ax^2+bx+c

> $2x^2+12x+7$
1. Take 2 out of the x terms: $2(x^2+6x)+7$
2. Complete the square: $2[(x+3)^2-9]+7$
3. Multiply out: **$2(x+3)^2-11$**
Turning point (−3, −11).

## Solve with the graph
find: use the graph to find estimates of the solutions, draw a suitable straight line

- = 0: read where it crosses the x-axis.
- x² − 6x + 5 = 2: read where it meets y = 2.
> With $y=x^2-6x+5$, solve $x^2-7x+6=0$.
Take the new one from the graph's:
$$(x^2-6x+5)-(x^2-7x+6)=x-1$$
Draw **y = x − 1** and read x: 1 and 6.

## Go on
[Quadratic Graph](form:Quadratic Graph)
[Quadratic equations](note:A18)
[Move a graph](note:A13)
