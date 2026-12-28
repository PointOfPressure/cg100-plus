ref: aqa B7, edexcel 2.7
group: aqa B: Algebra and functions, edexcel 2 Algebra and functions
find: sketch the curve graphs of functions cubic reciprocal asymptote modulus absolute value proportional proportion intersect axes asymtote quartic
find: sketch the graph of, state the equations of the asymptotes, show the coordinates where the curve meets the axes, number of solutions

# Graphs of Functions

A **sketch** needs: the right **shape**, where it crosses the **axes** (written on it), and its **asymptotes** (dashed, with their equations).
- Crosses the y-axis: put x = 0.
- Crosses the x-axis: put y = 0 and factorise.
- Factor once: goes **through**. Factor squared: **touches** and turns back.

## Cubics
find: sketch a cubic, y = x^2(x-3), repeated root touches the axis, positive cubic negative cubic

```fig 116
view 8 8 110 86 -3 3.4 -8 8
axes
plot (x+2)*x*(x-2) -2.6 2.6 blue thick
view 128 8 230 86 -2 4 -6 6
axes
plot x^2*(x-3) -1.4 3.6 blue thick
dot 0 0 3 red
view 248 8 350 86 -3 3 -8 8
axes
plot -(x^3) -2.1 2.1 blue thick
view
text 59 102 "x(x + 2)(x − 2)" c
text 179 102 "x²(x − 3)" c
text 299 102 "−x³" c
```
- **+x³** starts bottom left, ends top right. **−x³** the other way.
- x² as a factor: it touches the axis at 0.
**Quartic** (x⁴): +x⁴ starts and ends at the top, like a W. −x⁴: like an M. Read the factors the same way: $x^2(2x-1)^2$ touches at 0 and at $1/2$.

## a/x and a/x²
find: reciprocal graph, sketch y = 2/x + 3, vertical asymptote horizontal asymptote

```fig 136
view 10 8 160 96 -4 4 -4 4
axes
plot 1/x -4 -0.26 blue thick
plot 1/x 0.26 4 blue thick
view 190 8 340 96 -4 4 -1 7
axes
plot 1/x^2 -4 -0.38 blue thick
plot 1/x^2 0.38 4 blue thick
view
math 58 100 "y=a/x"
math 236 100 "y=a/x^2"
```
Here a > 0. Both have asymptotes **x = 0** and **y = 0**.
$y=a/(x+b)+c$ is $a/x$ moved: asymptotes **x = −b** and **y = c**.
! Asymptotes are lines: write "x = −2", not "−2".

## The modulus graph
find: sketch y = |2x-3|, modulus of a linear function, v shape, absolute value graph

The modulus |x| is the size of x, never negative: |−3| = 3.
To draw y = |ax + b|: draw the line, then reflect the part **below** the x-axis upwards.

```fig 122
view 20 12 180 104 -2 5 -4 5
axes "x" "y"
plot 2*x-3 -0.5 1.5 grey dash
plot abs(2*x-3) -0.9 3.9 blue thick
plot x 0 4.8 red
dot 1 1 3
dot 3 3 3
view
text 200 22 "y = |2x − 3|" blue bold
text 200 44 "y = x" red bold
text 200 70 "They meet at"
text 200 88 "x = 1 and x = 3"
```

## Solve with a modulus
find: solve |2x-3| = x, modulus equation, modulus inequality, solve |x| <

> Solve $|2x-3|=x$.
1. Right part of the V:
$$2x-3=x$$
so x = 3.
2. Left part, with a minus:
$$-(2x-3)=x$$
so x = 1.
3. **Check** both in the first equation: 3 = 3 and 1 = 1. Both are right.
And $|2x-3|>x$? From the graph the V is above the line for **x < 1 or x > 3**.
! Some answers are false: in $|2x-3|=-x$ they give |...| = a negative number. Always check, or look at the graph.
Two moduli, $|ax+b|=|cx+d|$: square both sides, or solve
$$ax+b=±(cx+d)$$

## Solutions are crossings
find: how many solutions does the equation have, by drawing a graph show, use the graph to solve

f(x) = g(x) has a solution at every **x** where the two curves cross.
+ "Explain why there is only one solution": the graphs of y = f(x) and y = g(x) cross **once**.

## Proportion
find: directly proportional, inversely proportional, constant of proportionality, varies as

| In words | Equation | Graph |
|---|---|---|
| y ∝ x | y = kx | line through (0, 0) |
| $y∝x^2$ | $y=kx^2$ | parabola |
| $y ∝ 1/x$ | $y=k/x$ | reciprocal curve |
Put in one pair of values to find **k** first.

## Go on
[Transformations](note:B9)
[Function: Domain, Range, Inverse](solve:Function: Domain, Range, Inverse)
[Search: graph](search:graph)
