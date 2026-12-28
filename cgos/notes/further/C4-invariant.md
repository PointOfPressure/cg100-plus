ref: aqa C4, edexcel 3.4, ocr 4.03g, mei Pm6
group: Matrices
find: invariant point invariant line line of invariant points fixed point unchanged matrix transformation invarient
find: find the equations of the invariant lines of the transformation, show that y=mx is an invariant line

# Invariant Points and Lines

**Invariant point:** $M*vec(x)=vec(x)$, it does not move. **Line of invariant points:** every point on it stays put. **Invariant line:** points on it may move, but **stay on the line**.

## Invariant points
1. Write $M*col(x,y)=col(x,y)$: two equations.
2. Both the same? The points lie on that line through O.
3. If not, only O is invariant.

## Invariant lines
find: method y=mx+c, image of (x, mx+c)

1. Take a point (x, mx + c) and multiply by M to get (X, Y).
2. The image is on the line: Y = mX + c.
3. Compare the x terms: a quadratic for m.
4. Compare the constants: which c go with each m.
! Stopping at y = mx. A line with c ≠ 0 may work too.
- y = mx + c leaves out upright lines. If the top right entry of M is 0, x = 0 is invariant as well.

## Worked example
$$M=[[3,1],[2,2]]$$
1. $X=3x+(mx+c)$ and $Y=2x+2(mx+c)$
2. Into Y = mX + c:
$$2x+2(mx+c)=m(3x+mx+c)+c$$
3. The x terms: $2+2m=m(3+m)$, so $m^2+m-2=0$
4. m = 1 or m = −2
5. Constants: $2c=mc+c$, so $c(1-m)=0$
6. m = 1: any c. **y = x + c**, for every c.
7. m = −2: c = 0. **y = −2x**

Invariant points: $3x+y=x$ and $2x+2y=y$ both give $y=-2x$. So $y=-2x$ is a **line of invariant points**, but y = x + c are only invariant lines.

## Image of a line
find: transformation maps the line L1 to the line L2, image of a line under a matrix, image of a plane

Line $vec(r)=vec(a)+λ*vec(b)$: its image is **$M*vec(a)+λ*M*vec(b)$**. So take one point and the direction through M. The image of a plane $vec(r)=vec(a)+λ*vec(b)+μ*vec(c)$ the same way.
Line y = mx + c: take the point (t, mt + c) through M, then get rid of t.

## Quick facts
find: invariant lines of a reflection, rotation

| Transformation | Invariant lines |
|---|---|
| reflection | the mirror (its points too), all lines at right angles to it |
| rotation (not 0° or 180°) | none |
| enlargement | every line through O |
@ aqa edexcel mei
+ Lines through O that are invariant are the **eigenvectors'** directions.
@ all

## Go on
[Work one out](solve:Further: Matrices)
@ aqa edexcel mei
[Eigenvalues](note:C10)
@ all
