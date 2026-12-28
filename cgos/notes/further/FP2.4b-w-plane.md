ref: edexcel FP2 4.2
boards: edexcel
group: FP2: Complex Numbers
option: edexcel FP2
find: transformation from the z-plane to the w-plane w = f(z) mobius w = z^2 w = 1/z image of a circle image of a line maps
find: show that the image of the circle under the transformation is a line, find the image of |z| = 1 under T

# z-Plane to w-Plane

T sends each z to w = f(z). To find what a line or circle becomes: **make z the subject**, put it into the condition on z.

## Method
1. z in terms of w.
2. Put it into |z| = 1, Re z = 2, …
3. |top| = |bottom| × number: now it is a locus in w.
4. If needed w = u + iv: an equation in u and v.

## Worked example
find: w = (z + i)/(z - i)

$w=(z+i)/(z-i)$ with |z| = 1
1. $w(z-i)=z+i$, so $z(w-1)=i(w+1)$
2. Make z the subject:
$$z=(i(w+1))/(w-1)$$
3. |z| = 1 gives $|w+1|=|w-1|$
4. Perpendicular bisector of −1 and 1: **the imaginary axis**, u = 0

## Condition on x or y
find: image of the line x = 1, image of the real axis

$w=1/z$, line $"Re"(z)=1/2$
1. z in terms of w:
$$z=1/w=(u-iv)/(u^2+v^2)$$
2. Its real part: $x=u/(u^2+v^2)=1/2$
3. $u^2+v^2-2u=0$, so $(u-1)^2+v^2=1$
4. **Circle**, centre 1, radius 1 (without 0)

## w = z²
$u=x^2-y^2$ and $v=2xy$. Line x = 1: $u=1-y^2$ and $v=2y$, so **$v^2=4(1-u)$**, a parabola.
|z| = r becomes |w| = r². A wedge of angle α becomes one of 2α.

## Good to know
- $w=(az+b)/(cz+d)$ sends circles and lines to circles or lines.
- A line comes out when the z with cz + d = 0 lies on the curve.
- **Region:** test one point inside.
- w = az + b: turn and enlarge by a, then move by b.

## Go on
[Work one out](solve:Further: w=f(z), w-Plane)
[Loci](note:FP2 4.1)
