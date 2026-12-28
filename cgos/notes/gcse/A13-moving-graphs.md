ref: A13
group: A: Algebra
find: transformations of graphs translate reflect f(x)+a f(x+a) -f(x) f(-x) shift graph translation vector
find: sketch the graph of y = f(x) + 3, the turning point of y = f(x) is, write down the coordinates of the point on y = f(x-2), describe the transformation

# Moving a Graph

| New graph | Moves |
|---|---|
| y = f(x) + a | **up** a |
| y = f(x + a) | **left** a |
| y = −f(x) | reflect in the **x-axis** |
| y = f(−x) | reflect in the **y-axis** |
Outside the bracket: y changes, as you expect. Inside: x changes, the **other** way round.
! f(x + 3) moves it 3 right.

## Try it
find: y = (x-a)^2 + b, slide the curve

```fig 116
slider A 0 -3 3 1 "y = f(x + a): a"
slider B 0 -3 3 1 "y = f(x) + b: b"
view 80 14 280 112 -5 5 -4 6
axes "x" "y"
plot x^2-1 grey dash
plot (x+A)^2-1+B blue thick
dot -A B-1 4 red
```

## What happens to a point
find: point P(2,5) lies on the graph of y = f(x), image of a point

> (2, 5) on y = f(x) goes to:
| Graph | Point |
|---|---|
| f(x) + 3 | (2, 8) |
| f(x + 3) | (−1, 5) |
| f(x − 3) | (5, 5) |
| −f(x) | (2, −5) |
| f(−x) | (−2, 5) |

Two changes in one: do both to the point. f(−x) + 2 sends (2, 5) to (−2, 7).

## The new equation
find: translate the curve by the vector, equation after translation

> y = x² moved by 4 right and 1 down: **$y=(x-4)^2-1$**
> $y=x^2+3x$ reflected in the x-axis: **$y=-x^2-3x$**
> Reflected in the y-axis, x becomes −x: **y = x² − 3x**

## With sin and cos
find: y = sin(x+90), y = cos x + 1

y = sin(x + 90°) is sin moved 90° left: it is **cos x**.
+ Describe with "translation" and a column vector, or "reflection" and the line.

## Go on
[Move a Graph](form:Move a Graph)
[Trig graphs](note:A12b)
[Translations and reflections](note:G7)
