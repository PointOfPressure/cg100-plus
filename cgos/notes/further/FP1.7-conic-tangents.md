ref: edexcel FP1 4.3
boards: edexcel
group: FP1: Conics
option: edexcel FP1
find: tangent normal to a parabola ellipse hyperbola rectangular hyperbola condition for y = mx + c to be a tangent parametric locus of the midpoint edexcel FP1 4.4 chord
find: show that an equation of the tangent at P is, find the equation of the locus of the midpoint as t varies

# Conics: Tangents, Loci

Find $dy/dx$ with the parameter:
$$dy/dx=dy/dt÷dx/dt$$
Then $y-y_1=m(x-x_1)$. Normal: gradient $-1/m$.

1. **Parabola** at $(at^2,2at)$
Tangent: $ty=x+at^2$
Normal: $y+tx=2at+at^3$
2. **Ellipse** at $(a*cos(t),b*sin(t))$
Tangent: $bx*cos(t)+ay*sin(t)=ab$
Normal: $ax*sin(t)-by*cos(t)=(a^2-b^2)*sin(t)*cos(t)$
3. **Hyperbola** at $(a*sec(t),b*tan(t))$
Tangent: $bx*sec(t)-ay*tan(t)=ab$
Normal: $ax*sin(t)+by=(a^2+b^2)*tan(t)$
4. **xy = c²** at $(ct,c/t)$
Tangent: $x+t^2*y=2ct$
Normal: $t^3*x-ty=c(t^4-1)$

+ Unless the question says "write down", derive it.

## When is y = mx + k a tangent?
find: condition for a line to touch the conic

| Conic | Condition |
|---|---|
| parabola y² = 4ax | $k=a/m$ |
| ellipse | $k^2=a^2*m^2+b^2$ |
| hyperbola | $k^2=a^2*m^2-b^2$ |

**Why:** put the line into the conic, a quadratic in x, discriminant 0.

## Two tangents, a chord
find: chord joining P and Q, tangents meet at

Points p and q on y² = 4ax: chord (p + q)y = 2x + 2apq. The tangents meet at (apq, a(p + q)). Chord through the focus: **pq = −1**.

## Locus
find: find the locus, eliminate the parameter

1. Write the point's x and y with t.
2. Get rid of t: from one put into the other, or $cos^2(t)+sin^2(t)=1$, $sec^2(t)-tan^2(t)=1$.
3. Give the equation, and which part of it if t is limited.
**Example:** the tangent at $P(at^2,2at)$ meets the y-axis at $Q(0,at)$. Find the locus of the midpoint of PQ.
1. $x=1/2*at^2$ and $y=3/2*at$
2. From y: $t=(2y)/(3a)$
3. Into x:
$$x=1/2*a×(4y^2)/(9a^2)$$
4. Tidy:
**$$y^2=9/2*ax$$**
a parabola.
! Mixing the t of the point with the x and y of the moving line. Name the fixed point's letter t only.

## Go on
[Work one out](solve:Further: Conic from its Focus)
[Focus and directrix](note:FP1 4.2)
