ref: A16
group: A: Algebra
find: equation of a circle centre origin x^2+y^2=r^2 radius tangent to a circle
find: find the equation of the tangent to the circle at the point, write down the radius of the circle, does the point lie inside the circle

# Circles on a Graph

$$x^2+y^2=r^2$$ learn
Centre (0, 0), radius r.
> $x^2+y^2=50$, so $r=sqrt(50)=5*sqrt(2)$.
! r = 50, or r = 25. The number is r **squared**.

## Tangent at a point
find: equation of tangent at (3,4), perpendicular to the radius

```fig 130
view 30 6 180 126 -7.5 7.5 -5.5 6.5
axes "x" "y"
circle 0 0 50 blue
line 0 0 3 4 green thick
line -0.3 6.475 7.5 0.625 red thick
dot 3 4 4 red
view
text 195 20 "x² + y² = 25" blue
text 195 42 "radius to (3, 4): 4/3" green
text 195 64 "tangent: −3/4" red
text 195 86 "They meet at 90°."
```
1. Gradient of the radius: $y/x=4/3$
2. The tangent is perpendicular: $-3/4$
3. Put (3, 4) in: $4=-3/4×3+c$, so $c=25/4$
4. **$y=-3/4*x+25/4$**, or 3x + 4y = 25
+ Say or show that the tangent is at right angles to the radius.
! Using $4/3$ for the tangent.

## Is a point on it?
find: does the point (4,5) lie on the circle, inside or outside

Work out x² + y² and compare with r².
> (4, 5), r² = 36: $4^2+5^2=16+25=41$, more than 36, so **outside**.

## Where a line meets it
find: line and circle intersect, points of intersection

Put the line into the circle: simultaneous equations.
[Line and curve](note:A19)

## Another centre
find: centre of the circle is (2,1) find the tangent at A, circle not centred at the origin
The radius goes from the **centre**, so take away the centre first.
> Centre (2, 1), tangent at (5, 5).
1. Radius: $(5-1)/(5-2)=4/3$
2. Tangent: $-3/4$
3. Put (5, 5) in: $5=-3/4×5+c$, so $c=35/4$
4. $y=-3/4*x+35/4$, or **3x + 4y − 35 = 0**

## Go on
[Circle, Tangent](form:Circle, Tangent)
[Perpendicular lines](note:A9b)
