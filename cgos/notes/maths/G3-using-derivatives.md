ref: aqa G3, edexcel 7.3
group: aqa G: Differentiation, edexcel 7 Differentiation
find: tangent normal stationary points turning points maximum minimum increasing decreasing function optimisation optimise nature inflection
find: find the equation of the tangent to the curve at the point, find the equation of the normal, set of values of x for which f is increasing, find the coordinates of the stationary point, determine its nature, show that the function is increasing, find the maximum volume, minimum surface area

# Tangents, Turning Points, Largest

- **Tangent** at x = a: gradient f'(a), through (a, f(a)).
- **Normal:** gradient **$-1/f'(a)$**, through the same point.
- **Stationary point:** f'(x) = 0. Solve, then find y.
- **Turning point:** a maximum or a minimum. Every turning point is stationary, but not the other way round.
- **Its nature:** f'' > 0 is a **minimum**, f'' < 0 a **maximum**.

```fig 108
view 14 6 200 102 -0.5 4.3 -1 6.5
axes "" ""
plot x^3-6*x^2+9*x+1 -0.2 4.15 blue thick
line 0.3 5 1.7 5 red thick
line 2.3 1 3.7 1 red thick
dot 1 5 3 red
dot 3 1 3 red
dot 2 3 3 green
view
text 214 16 "y = x³ − 6x² + 9x + 1" blue
text 214 38 "maximum (1, 5)" red
text 214 56 "inflection (2, 3)" green
text 214 74 "minimum (3, 1)" red
```

## Stationary points
find: worked example, nature, second derivative test, first derivative test, sign of dy/dx either side

> $y=x^3-6x^2+9x+1$
1. Differentiate and put it = 0:
$$dy/dx=3x^2-12x+9$$
$$3(x-1)(x-3)=0$$
so x = 1 or x = 3.
2. y = 5 or 1: **(1, 5) and (3, 1)**
3. Differentiate again:
$$d^2*y/dx^2=6x-12$$
4. At x = 1: −6 < 0, **maximum**. At x = 3: 6 > 0, **minimum**.
! If f'' = 0 there, the test says nothing. Look at the sign of f' just left and right: + to − maximum, − to + minimum, the same sign: a stationary **inflection**.
+ Write the number and the "< 0", then the word.

## Tangent and normal
find: equation of the tangent at the point where x = 0, normal line, perpendicular

**The same curve at x = 0:** y = 1 and $dy/dx=9$.
- Tangent: y = 9x + 1
- Normal: $y=-1/9*x+1$
**Tangents parallel to y = 9x:** solve f'(x) = 9.

## Increasing and decreasing
find: show that f is an increasing function, for which values of x is f decreasing, range of values

**Increasing** where f'(x) > 0, **decreasing** where f'(x) < 0.
Above: decreasing for **1 < x < 3**, increasing for x < 1 or x > 3.
**"Show that it is increasing for all x":** complete the square of f'.
$$f'(x)=3x^2-6x+5$$
$$=3(x-1)^2+2$$
That is at least 2, so it is always > 0.

## Concave, convex, inflection
find: find the point of inflection, where is the curve convex

1. Solve $f''(x)=0$: $6x-12=0$, so x = 2, the point (2, 3)
2. x < 2: f'' < 0, **concave**. x > 2: f'' > 0, **convex**
3. f'' changes sign, so it **is** a point of inflection.

## Largest and smallest: optimise
find: optimisation, open box, cylinder, show that S =, minimum surface area, use the volume to eliminate h

1. Write what is asked for, with two letters.
2. Use the other fact to get rid of one letter.
3. Differentiate, put = 0, solve.
4. Prove max or min with the second derivative.
5. **Answer the question**: the value, with units.

> A closed cylinder holds 500 cm³. Least surface?
1. The surface and the volume:
$$S=2πr^2+2πrh$$
$$πr^2*h=500$$
2. h out of the second one, into S:
$$h=500/(πr^2)$$
$$S=2πr^2+1000/r$$
3. Differentiate and put it = 0:
$$dS/dr=4πr-1000/r^2=0$$
$$r^3=250/π$$
so **r = 4.30 cm**.
4. A minimum, because r is positive:
$$d^2*S/dr^2=4π+2000/r^3>0$$
5. **S = 349 cm²**

## Nearest point on a curve
find: shortest distance from a point to a curve, closest point, minimum distance, distance PQ

> The point of y = x² nearest to (3, 0)
P is (x, x²). D is least when **D²** is least.
1. Pythagoras:
$$D^2=(x-3)^2+x^4$$
2. Differentiate and put it = 0:
$$2(x-3)+4x^3=0$$
$$2x^3+x-3=0$$
so x = 1.
3. P is (1, 1):
**$$D=√(4+1)=√5$$**
Or: the **normal** at P goes through the other point.

## Go on
[Stationary Points](solve:Stationary Points)
[Tangent and Normal](solve:Tangent and Normal)
[Largest or Smallest: Area, Volume](solve:Largest or Smallest: Area, Volume)
[Search: stationary points](search:stationary points)
