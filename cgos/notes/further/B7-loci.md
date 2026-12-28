ref: aqa B7, edexcel 2.7, ocr 4.02o, mei Pj11
group: Complex Numbers
find: ocr 4.02p
find: locus loci argand diagram circle perpendicular bisector half line region shade |z-a|=r |z-a|=|z-b| arg(z-a)=theta
find: sketch the locus, shade the region, greatest value of arg z, least value of |z|, maximum minimum modulus

# Loci on an Argand Diagram

Read |z − a| as the **distance** from z to a, and arg(z − a) as the **direction** of z seen from a. So first write the left side as "z − something".

## The three loci
find: equation of a circle in complex form, half-line, cartesian equation of locus

```fig 130
step 1
circle 170 62 46 blue thick
dot 170 62
text 176 70 "a"
line 170 62 203 30 grey
text 178 38 "r" grey
cap **|z − a| = r**: a circle, centre a, radius r. < r is inside, > r outside.
step 2
dot 110 90
dot 230 40
text 104 100 "a" r
text 236 34 "b"
line 110 90 230 40 dash grey
line 145 5 195 125 blue thick
cap **|z − a| = |z − b|**: the perpendicular bisector of the line from a to b.
step 3
line 130 100 320 100 dash grey
line 132.6 98.5 250 30 blue thick
circle 130 100 3
text 122 110 "a"
arc 130 100 34 0 30
text 172 90 "θ"
cap **arg(z − a) = θ**: a half-line from a at angle θ. The point a itself is **not** in it.
```
+ $|z+2-i|=|z-(-2+i)|$: the centre is −2 + i. **Both signs change.**
! A full line for arg(z − a) = θ. It goes one way only.
@ aqa
- AQA asks for the circle and the half-line. The second drawing, |z − a| = |z − b|, is for the other boards.
@ all

## Regions
find: shade region satisfied by inequalities, strict inequality dashed line

1. Draw each boundary: solid for ≤ and ≥, dashed for < and >.
2. |z − a| ≤ |z − b| is the side **nearer a**.
3. α ≤ arg(z − a) ≤ β is a wedge with its corner at a.
4. Shade where all of them hold, and say so.

## Least and greatest values
find: maximum value of |z| on the circle, minimum arg z, tangent from origin

```fig 138
view 30 8 162 132 -1 7 -0.7 6.8
axes "Re" "Im"
line 0 0 4.2 5.6 grey
circle 3 4 33 blue thick
dot 3 4
step 1
dot 1.8 2.4 4 red
dot 4.2 5.6 4 red
view
text 214 40 "Least |z| = d − r" red
text 214 60 "Greatest |z| = d + r" red
text 214 80 "d: from O to the centre" grey
cap |z − 3 − 4i| = 2: d = 5, so |z| goes from **3 to 7**, on the line from O through the centre.
step 2
view 30 8 162 132 -1 7 -0.7 6.8
line 0 0 1.52 6.44 red
line 3 4 1.05 4.46 grey
dot 1.05 4.46 4 red
view
text 214 40 "Greatest arg z:" red
text 214 60 "the tangent from O" red
cap arg of the centre + arcsin(r ÷ d) = arctan(4/3) + arcsin(2/5) = 0.927 + 0.412 = **1.34**
```

+ If O is inside the circle, the least |z| is r − d.

## Turn it into x and y
find: cartesian equation of the locus

Put z = x + iy. Then $|z-3-4i|=2$ becomes
$$(x-3)^2+(y-4)^2=4$$

## Go on
[Draw one](solve:Further: Argand Diagram, Loci)
@ edexcel
[Loci with a ratio](note:FP2 4.1)
@ all
