ref: aqa C2, edexcel 3.2
group: aqa C: Coordinate geometry, edexcel 3 Coordinate geometry
find: circle centre radius diameter tangent normal chord semicircle right angle equation of a circle completing the square circumcircle cirlce
find: find the centre and radius, find the equation of the tangent to the circle at, show that the line is a tangent, show that the point lies outside the circle

# Circles

$$(x-a)^2+(y-b)^2=r^2$$ learn
Centre (a, b), radius r.
**$$(x-3)^2+(y+2)^2=25$$**
has the centre (3, −2) and the radius 5.
! Signs turn round, and the right side is r **squared**: 25 means r = 5.

## Three facts
find: angle in a semicircle, perpendicular from the centre bisects the chord, tangent perpendicular to the radius

```fig 128
circle 62 56 44 blue thick
line 18 56 106 56
poly 18 56 84 18 106 56 red
line 77.6 21.7 81.3 28.1 87.7 24.4 red
dot 62 56
text 6 56 "A"
text 111 56 "B"
text 88 9 "C"
text 62 114 "90° here" c
circle 181 56 44 blue thick
line 143 78 219 78 red thick
line 181 56 181 78 dash
line 181 71 188 71 188 78
dot 181 56
line 160 74 160 82
line 202 74 202 82
text 181 114 "chord halved" c
circle 300 56 44 blue thick
line 300 56 330.8 24.6
line 306 0.4 354 47.4 red thick
dot 300 56
line 324.5 31.1 318.1 24.8 324.4 18.4
text 300 114 "tangent" c
```
1. The angle in a **semicircle** is 90°. And back: A, B, C on the circle and angle C = 90°, then AB is a **diameter**.
2. The perpendicular from the centre to a **chord** cuts it in half.
3. The **tangent** is perpendicular to the **radius** where it touches.

## Find the centre and radius
find: x^2 + y^2 + 6x - 4y = 3, complete the square for x and y, write in the form (x-a)^2+(y-b)^2

> $x^2+y^2-6x+4y-12=0$
1. Complete both squares:
$$(x-3)^2-9+(y+2)^2-4-12=0$$
2. Numbers to the right:
$$(x-3)^2+(y+2)^2=25$$
3. **Centre (3, −2), radius 5**
@ edexcel
Also written $x^2+y^2+2fx+2gy+c=0$: centre (−f, −g), radius $√(f^2+g^2-c)$.
@ all
If the right side comes out negative, there is no such circle.

## Tangent at a point
find: equation of the tangent to the circle at the point, normal to a circle, gradient of the radius

> Tangent to $(x-3)^2+(y+2)^2=25$ at P(6, 2)
1. Gradient of the radius:
$$(2-(-2))/(6-3)=4/3$$
2. The tangent is perpendicular to it: $-3/4$
3. Through P:
**$$y-2=-3/4*(x-6)$$**
or 3x + 4y − 26 = 0.
The **normal** at P is the radius made longer: it goes through the centre.
Length of a tangent from a point T: Pythagoras, $√(CT^2-r^2)$.

## Line and circle
find: intersect, does the line meet the circle, shortest distance from the circle, tangent to the circle find k, length of chord

Put the line into the circle and use the discriminant: > 0 two points, = 0 a **tangent**, < 0 it misses.
**Chord length:** half of it is $√(r^2-d^2)$, d = distance from the centre to the chord.
**In, on or out?** Work out the distance from the point to the centre. Less than r: inside. More: outside.
**Two circles**, distance between the centres d: they touch outside when d = r₁ + r₂, inside when d is the difference of the radii.

## Circle from points
find: circle through three points, AB is a diameter find the equation, circumcircle of a triangle

- **AB is a diameter:** centre = midpoint of AB, radius = half of AB.
- **Three points:** the perpendicular bisectors of two chords meet at the centre. First check for a right angle: then the side opposite it is a diameter.

## Go on
[Circle: Centre, Radius, Points](solve:Circle: Centre, Radius, Points)
[Implicit differentiation](note:G5)
[Search: circle](search:circle)
