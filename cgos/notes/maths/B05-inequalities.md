ref: aqa B5, edexcel 2.5
group: aqa B: Algebra and functions, edexcel 2 Algebra and functions
find: inequality inequalities set notation interval region shade dashed solid line greater than less than union intersection solve inequalites
find: find the values of x for which, set of values, give your answer in set notation, both inequalities, shade the region

# Inequalities

**Quadratic:** find the roots, **sketch** it, read off where it is above or below 0.
U shape (a > 0):
- **< 0** is **between** the roots: p < x < q
- **> 0** is **outside** them: x < p **or** x > q
! Multiply or divide by a **negative** number: turn the sign round.
! Never write p > x > q for "outside". It needs two parts and "or".

## Quadratic, step by step
find: solve quadratic inequality, sketch, x^2 - x - 6 > 0

```fig 110
view 20 8 170 96 -4 5 -8 8
axes "x"
plot x^2-x-6 -3.3 4.3 blue thick
plot x^2-x-6 -3.3 -2 red thick
plot x^2-x-6 3 4.3 red thick
dot -2 0 3
dot 3 0 3
text -2.2 -1.6 "−2" r
text 3.3 -1.6 "3"
view
text 190 20 "x² − x − 6 > 0"
text 190 42 "(x + 2)(x − 3) > 0"
text 190 64 "Red: above the axis"
text 190 86 "x < −2 or x > 3" red bold
```
For $x^2-x-6<0$ the answer is −2 < x < 3.

## With a fraction
find: inequality with x in the denominator, 1/x > 2, multiply by x squared

! Don't multiply by x: it could be negative. Multiply by **x²**, which is positive.
> Solve $6/x>2$, x ≠ 0.
1. Times x²:
$$6x>2x^2$$
2. All on one side, then factorise:
$$2x^2-6x<0$$
$$2x(x-3)<0$$
3. Between the roots: **0 < x < 3**

## Set notation
find: write in set notation, interval notation, union, intersection, and, or, square brackets round brackets

| Words | Set | Interval |
|---|---|---|
| x < 2 | {x : x < 2} | (−∞, 2) |
| −1 ≤ x < 4 | {x : x ≥ −1} ∩ {x : x < 4} | [−1, 4) |
| x < −2 or x > 3 | {x : x < −2} ∪ {x : x > 3} | (−∞, −2) ∪ (3, ∞) |
**∪** is "or" (either). **∩** is "and" (both). Square bracket: the end is **in**. Round: it is not.

## Two at once
find: values of x which satisfy both inequalities, number line

Solve each one. Draw both on one number line. "Both" is where they **overlap**.
> $2x+1>3$ and $x^2<16$
1. The first gives x > 1.
2. The second gives −4 < x < 4.
3. They overlap for **1 < x < 4**.

## Regions on a graph
find: shade the region, label the region R, y > x + 1, dotted line, define the region by inequalities

```fig 122
view 20 10 170 112 -1 5 -1 6
poly 0 1 0.5 0.625 1 0.5 1.5 0.625 2 1 2.5 1.625 3 2.5 3.5 3.625 4 5 fill:blue white thin
axes "x" "y"
plot x+1 -1 4.8 blue dash thick
plot x^2/2-x+1 -1 4.3 red thick
text 2 2 "R" c bold
view
text 190 14 "Dashed: y < x + 1" blue
text 190 36 "Solid:" red
math 190 44 "y≥1/2*x^2-x+1" red
text 190 92 "Dashed: < or >"
text 190 110 "Solid: ≤ or ≥"
```
**y >** is above the line, **y <** is below it. To check, put one point in, such as (0, 0).

## Go on
[Search: inequality](search:inequality)
[Where a function is increasing](note:G3#Increasing and decreasing)
