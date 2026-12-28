ref: edexcel FP2 4.1
boards: edexcel
group: FP2: Complex Numbers
option: edexcel FP2
find: loci argand diagram |z-a| = k|z-b| circle of apollonius arg((z-a)/(z-b)) arc of a circle regions further loci
find: show that the locus is a circle, find the centre and radius, sketch the locus of points arg((z-4)/z) = pi/4

# Further Loci

- $|z-a|=k|z-b|$, k ≠ 1: a **circle** (k = 1: perpendicular bisector)
- $arg((z-a)/(z-b))=β$: an **arc** of a circle from a to b, without a and b

## |z − a| = k|z − b|
find: circle of apollonius centre radius

Example: $|z-6|=2|z|$
1. z = x + iy, square: $(x-6)^2+y^2=4(x^2+y^2)$
2. $3x^2+3y^2+12x-36=0$, divide by 3
3. $(x+2)^2+y^2=16$: centre **−2**, radius **4**
! Forgetting to square k.

## The arc
find: arg((z-a)/(z-b)) = beta arc subtended angle

arg(z − a) − arg(z − b) = β: from z the distance ab is seen under the angle β.
```fig 124
view 60 4 300 116 -3.6 8.4 -0.6 5.0
axes "Re" "Im"
arc 2 2 56.6 -45 225 blue thick
line 0.13 0.11 4.24 3.72 grey
line 4.01 0.17 4.24 3.72 grey
circle 0 0 3 red
circle 4 0 3 red
dot 4.24 3.72 3
dot 2 2 2 grey
view
text 228 24 "z"
text 220 113 "4" red
text 123 113 "0" red
text 246 38 "arg((z − 4)/z) = π/4"
text 246 54 "centre 2 + 2i"
text 246 70 "radius 2√2"
```
| β | Arc |
|---|---|
| $β<π/2$ | larger than half a circle |
| $β=π/2$ | half a circle, ab the diameter |
| $β>π/2$ | smaller than half |

**Which side?** β > 0: go round the arc from a to b **anticlockwise**. Test one point: z = 2 + 5i has arg(z − 4) > arg z, so above.
**Centre:** on the perpendicular bisector of ab. The angle at the centre is **2β**:
$$"radius"=(1/2*|a-b|)/sin(β)$$
+ Mark a and b with open circles.
! Drawing the whole circle.

## Regions
find: shade the region, inequalities p ≤ Re z ≤ q

α ≤ arg(z − z₁) ≤ β: a wedge from z₁. p ≤ Re z ≤ q: a strip. ≤ a full line, < a broken one.

## Go on
[First loci](note:B7)
[w-plane](note:FP2 4.2)
