ref: aqa F5, edexcel FP1 5.1, ocr 4.04g, mei Pv7
option: edexcel FP1
group: Further Vectors
find: ocr 8.04a, ocr 8.04b, ocr 8.04c, ocr 8.04d, ocr 8.04e
find: vector product cross product a x b perpendicular vector area of a triangle parallelogram right hand rule mei Pv8 ocr 8.04 crossproduct
find: find a vector perpendicular to both, find the exact area of triangle ABC

# Vector Product

**a × b** is at right angles to both a and b. Its length is $|vec(a)||vec(b)|*sinθ$.
$$col(a_1,a_2,a_3)×col(b_1,b_2,b_3)=col(a_2*b_3-a_3*b_2,a_3*b_1-a_1*b_3,a_1*b_2-a_2*b_1)$$ given

## Work it out
find: how to calculate a cross product by hand

$$col(2,1,0)×col(1,1,2)$$
1. Top: $1×2-0×1=2$
2. Middle: $0×1-2×2=-4$
3. Bottom: $2×1-1×1=1$
4. Answer:
**$$col(2,-4,1)$$**
+ Check: its scalar product with each of the two is 0.
! The sign of the middle one.

## Rules
find: a x b = -b x a, a x a = 0, parallel vectors

| | |
|---|---|
| b × a | −(a × b): order matters |
| a × a | 0 |
| a × b = 0 | a and b are **parallel** (or one is 0) |
| a × (b + c) | a × b + a × c |
| i × j, j × k, k × i | k, i, j |

**Direction:** right hand, fingers curl from a to b, the thumb is a × b.

$$|vec(a)×vec(b)|^2+(vec(a)·vec(b))^2=|vec(a)|^2*|vec(b)|^2$$ learn
As sin² + cos² = 1. With $|vec(a)×vec(b)|=6$, $vec(a)·vec(b)=8$ and $|vec(a)|=5$:
$$36+64=25|vec(b)|^2$$
so $|vec(b)|=2$.

## Areas
find: area of a triangle using the vector product

| Shape | Area |
|---|---|
| parallelogram on a, b | $\|vec(a)×vec(b)\|$ |
| triangle ABC | $1/2*\|vec(AB)×vec(AC)\|$ |

The triangle with $vec(AB)=col(2,1,0)$ and $vec(AC)=col(1,1,2)$ has the area
**$$1/2*√(4+16+1)=1/2*√21$$**
@ aqa edexcel ocr

## A line
find: (r-a) x b = 0

$(vec(r)-vec(a))×vec(b)=0$ is the line through a with direction b: r − a is parallel to b. If you meet $vec(r)×vec(b)=vec(c)$, find one point r that fits; b is the direction.
@ edexcel ocr

## Triple product
find: scalar triple product a.(b x c), volume of a tetrahedron parallelepiped, 5.2

a·(b × c) is the determinant with a, b, c as its rows.
| Solid | Volume |
|---|---|
| parallelepiped | $\|vec(a)·(vec(b)×vec(c))\|$ |
| tetrahedron | $1/6*\|vec(a)·(vec(b)×vec(c))\|$ |

It is 0 when a, b, c lie in one plane.
@ all

## Go on
[Work one out](solve:Further: Vector Product u×v)
[Planes](note:F2)
[Distances](note:F6b)
