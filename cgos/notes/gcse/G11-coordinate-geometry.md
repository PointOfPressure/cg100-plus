ref: G11
group: G: Geometry and measures
find: coordinates midpoint length of a line segment distance between two points ratio on a line parallelogram vertices grid A8
find: work out the coordinates of the midpoint, find the length of AB, AP : PB = 2 : 3 find P, find the coordinates of D, area of triangle on a grid

# Shapes on a Grid

> A(1, 2) and B(7, 10)
| Find | How | Here |
|---|---|---|
| midpoint | mean of the x, mean of the y | (4, 6) |
| length | $"Pythagoras: "sqrt(6^2+8^2)$ | 10 |
| gradient | $8/6$ | $4/3$ |

```fig 118
view 30 6 190 112 -1 9 -1 11.5
axes "x" "y"
line 1 2 7 10 blue thick
line 1 2 7 2 7 10 grey dash
dot 1 2 4 blue
dot 7 10 4 blue
dot 4 6 4 red
text 4 1 "6" c grey
text 7.6 6 "8" c grey
text 3 7 "M" c red bold
view
text 215 30 "length² = 6² + 8² = 100"
text 215 50 "length = 10" bold
text 215 74 "M = (4, 6)" red
```

## A point that divides the line
find: AP : PB = 1 : 3, ratio, divides the line

> A(1, 2), B(11, 7), AP : PB = 2 : 3
1. P is $2/5$ of the way from A
2. Across 10, up 5: $2/5$ of them is 4 and 2
3. **P(5, 4)**
! $2/3$ of the way. There are 2 + 3 = 5 parts.

## Go past B
> AB : BC = 1 : 2, A(1, 1), B(3, 4): B to C is twice (2, 3): **C(7, 10)**.

## The fourth corner
find: parallelogram ABCD find D

In a parallelogram ABCD, D = A + C − B, for x and for y.
> A(1, 1), B(4, 2), C(6, 5): **D(3, 4)**

## Which shape is it?
find: show that ABCD is a rectangle, show that the triangle is isosceles

| Show | With |
|---|---|
| isosceles | two lengths equal |
| right angle | gradients multiply to −1 |
| parallelogram | two pairs of equal gradients |
| rhombus | four equal lengths |

## Go on
[Ratio on a Line](form:Ratio on a Line)
[Straight lines](note:A9)
[Perpendicular lines](note:A9b)
[Vectors](note:G25)
