ref: G18
group: G: Geometry and measures
find: arc length sector area perimeter of a sector segment angle of sector pizza slice
find: work out the perimeter of the sector, work out the angle, area of the shaded segment, give your answer in terms of pi

# Arcs and Sectors

A sector is a **fraction** of the circle: angle ÷ 360.
**$$"Arc"=θ/360×2πr$$** learn
**$$"Area"=θ/360×πr^2$$** learn
> θ = 80°, r = 9
- arc: $80/360×18π$ = **4π** = 12.6
- area: $80/360×81π$ = **18π** = 56.5
**Perimeter**: arc + r + r = 4π + 18 = 30.6
! Leaving out the two radii, or adding them when only the arc is asked.

## Find the angle or the radius
find: work out the angle at the centre, find r given area

> Arc 10, r = 8: $θ=10/(16π)×360$ = **71.6°**
> Area 30π, θ = 120°
1. $1/3*πr^2=30π$
2. $r^2=90$
3. $r=3sqrt(10)$ = **9.49**

## Segment
find: area of a segment, shaded region between chord and arc

```fig 96
line 79 13 60 84 131 65 thick
arc 60 84 74 15 75 blue thick
line 79 13 131 65 red thick
arc 60 84 14 15 75
text 160 24 "segment = sector − triangle" bold
text 160 48 "triangle = ½r² sin θ"
```
> r = 6, θ = 60°
1. Sector: $60/360×36π=6π$, which is 18.850
2. Triangle: $1/2×36×sin(60°)=15.588$
3. Segment: **3.26**

## Cone from a sector
find: net of a cone, sector folded into a cone

The arc becomes the circle at the base: $θ/360×2πl=2πr$, so $r=l×θ/360$.
> l = 12, θ = 150°: r = **5**.

## From the perimeter
find: a sector has perimeter 4pi + 16 work out the area
> Perimeter 4π + 16. Find the area.
1. The part without π is the two radii: 2r = 16, **r = 8**
2. The arc is 4π out of 16π, a quarter: 90°
3. $1/4×64π$ = **16π**
## Circles that overlap
find: two circles through each other's centres, three circles, shaded region overlapping circles
Join the centres to the crossings: all radii, so **equilateral** triangles, 60° each. The overlap is two segments.
> Two circles of radius 6, each through the other's centre: segments of 120°.
1. One: $12π-1/2×36×sin(120°)$
2. $=12π-9sqrt(3)$
3. Overlap, two of them: **$24π-18sqrt(3)$** = 44.2

## Go on
[Arc, Sector (Degrees)](form:Arc, Sector (Degrees))
[Circles](note:G17)
[½ab sin C](note:G22)
