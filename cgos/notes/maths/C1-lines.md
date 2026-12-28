ref: aqa C1, edexcel 3.1
group: aqa C: Coordinate geometry, edexcel 3 Coordinate geometry
find: straight line equation of a line gradient intercept parallel perpendicular midpoint distance perpendicular bisector linear model collinear paralell
find: find the equation of the line through, in the form ax + by + c = 0, show that the triangle is right angled, show that ABCD is a parallelogram rhombus

# Straight Lines

$$y-y₁=m(x-x₁)$$ learn
| For A(x₁, y₁) and B(x₂, y₂) | |
|---|---|
| gradient m | $(y_2-y_1)/(x_2-x_1)$ |
| midpoint | $((x_1+x_2)/2,(y_1+y_2)/2)$ |
| length AB | $√((x_2-x_1)^2+(y_2-y_1)^2)$ |
**Parallel:** the same gradient. **Perpendicular:** m₁ × m₂ = −1, so turn it over and change the sign: $2/3$ goes to $-3/2$.

## Equation of a line
find: line through two points, integers a b and c, line perpendicular to, line through a point

> Through A(−1, 5) and B(3, −1), in the form ax + by + c = 0
1. Gradient:
$$m=(-1-5)/(3-(-1))=-6/4=-3/2$$
2. Through A:
$$y-5=-3/2*(x+1)$$
3. Times 2, all on one side:
$$2y-10=-3x-3$$
**$$3x+2y-7=0$$**
Check with B: 9 − 2 − 7 = 0.
**The gradient of ax + by + c = 0** is $-a/b$: make y the subject to see it.
Vertical line: x = a, no gradient. Horizontal line: y = b, gradient 0.
! "a, b and c are integers": multiply the fractions out.

## Perpendicular bisector
find: perpendicular bisector of AB, equidistant from two points

```fig 166
view 50 10 132.25 104 -2 5 -2 6
axes "x" "y"
line -1 5 3 -1 blue thick
line -1.4 0.4 4.4 4.267 red thick
dot -1 5 3
dot 3 -1 3
dot 1 2 3 red
text -1.9 5 "A"
text 3.5 -1 "B"
text 1.2 1.2 "M"
view
text 190 8 "Midpoint of AB: M(1, 2)"
text 190 45 "Gradient of AB:" blue
math 296 30 "-3/2" blue
text 190 93 "So its gradient:" red
math 296 78 "2/3" red
math 190 126 "y-2=2/3*(x-1)" red
```
Through the **midpoint**, at **right angles**. Every point on it is the same distance from A and B.

## Which shape is it?
find: prove that it is a square rectangle rhombus kite trapezium, right-angled triangle, isosceles

| To show | Show that |
|---|---|
| right angle | m₁ × m₂ = −1, or Pythagoras |
| isosceles | two lengths are equal |
| parallelogram | both pairs of sides parallel |
| rhombus | parallelogram, adjacent sides equal |
| rectangle | parallelogram with a right angle |
| square | a rectangle **and** a rhombus |
Trapezium: one pair of parallel sides. Kite: two pairs of equal **adjacent** (next to each other) sides.
+ Show the numbers, then write the sentence with the reason.
**Collinear** (on one line): AB and BC have the same gradient, and B is on both.

## Lines as models
find: interpret the gradient in context, what does the intercept represent, linear model

- **Gradient**: how much y changes when x goes up by **1**, with units: "£12 for each extra day".
- **Intercept**: y when x = 0, "the fixed cost".
! Outside the data the line may stop being true.

## Go on
[Points: Parallel, Which Shape?](solve:Points: Parallel, Which Shape?)
[Search: lines and points](search:lines and points)
[Circles](note:C2)
