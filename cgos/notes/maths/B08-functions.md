ref: aqa B8, edexcel 2.8
group: aqa B: Algebra and functions, edexcel 2 Algebra and functions
find: function functions domain range composite inverse one-to-one many-to-one mapping fg gf f^-1 self inverse
find: find the range of f, state the domain of the inverse, explain why f has no inverse, find fg(x), solve fg(x) = gf(x)

# Functions

**Domain**: the x values that go in. **Range**: the y values that come out.
**fg(x)** means f(g(x)): do **g first**, then f.
**$f^(-1)$** undoes f: swap x and y, then make y the subject.
| | $f$ | $f^(-1)$ |
|---|---|---|
| domain | D | **range of f** |
| range | R | **domain of f** |
! $f^(-1)(x)$ is **not** $1/f(x)$.

## Domain and range
find: find the range, largest possible domain, set of values of f(x)

```fig 118
view 20 10 170 104 -1 5 -2 7
axes "x" "f(x)"
plot (x-2)^2+1 0 4 blue thick
dot 2 1 3 red
dot 0 5 3
dot 4 5 3
view
text 190 20 "f(x) = (x − 2)² + 1"
text 190 40 "for 0 ≤ x ≤ 4"
text 190 66 "Lowest at the vertex: 1" red
text 190 86 "Range: 1 ≤ f(x) ≤ 5" bold
```
- Sketch it. Look at the ends **and** at the turning point.
- x that can't go in: they make a bottom 0, a root of a negative, or ln of 0 or less.
+ Write the range with **f(x)** or y, the domain with **x**.

## Composite functions
find: composite function, gf(x), ff(x), do g first, order of functions

> $f(x)=x^2+1$ and $g(x)=2x-3$
- **fg(x)**, g goes in first:
$$f(2x-3)=(2x-3)^2+1$$
- **gf(x)**, f goes in first:
$$g(x^2+1)=2(x^2+1)-3=2x^2-1$$
- **fg(2)**: g(2) = 1, and f(1) = 2
**fg exists** only if the **range of g** fits inside the **domain of f**.
! $f^2(x)$ here means ff(x), not $(f(x))^2$.

## Inverse functions
find: find the inverse function, show that f is self inverse, f inverse of x

> $f(x)=(3x+1)/(x-2)$, x ≠ 2. Find $f^(-1)(x)$.
1. Write y for f(x):
$$y=(3x+1)/(x-2)$$
2. Times the bottom:
$$y(x-2)=3x+1$$
3. All x on one side, x out:
$$xy-3x=2y+1$$
$$x(y-3)=2y+1$$
4. Divide:
$$x=(2y+1)/(y-3)$$
5. Swap the letters:
**$$f^(-1)(x)=(2x+1)/(x-3)$$**
with x ≠ 3.
+ Swap the letters at the end, and give the domain if it asks for the **function**.
$f(f^(-1)(x))=x$. Self-inverse: ff(x) = x.

## When is there an inverse?
find: explain why f does not have an inverse, one-one, many-one, restrict the domain

Only a **one-to-one** function has an inverse: every y comes from one x. Test: no horizontal line crosses the graph twice.
+ "f(1) = f(3), so f is many-to-one, so it has no inverse."
To give x² an inverse, cut its domain: x ≥ 0.

## The graph of the inverse
find: sketch y = f^-1(x), reflect in the line y = x, where does f meet its inverse

```fig 126
view 40 10 142 112 -2 5 -2 5
axes "x" "y"
plot x -2 5 grey dash
plot e^x -2 1.6 blue thick
plot ln(x) 0.14 5 red thick
view
text 180 24 "y = f(x)" blue bold
text 180 46 "y = f⁻¹(x)" red bold
text 180 68 "y = x" grey bold
text 180 92 "(a, b) goes to (b, a)"
```
A **reflection in y = x**. If f is increasing, $f$ and $f^(-1)$ can only meet on y = x: solve f(x) = x.

## Go on
[Function: Domain, Range, Inverse](solve:Function: Domain, Range, Inverse)
[Search: inverse function](search:inverse function)
[eˣ and ln x](note:F3)
