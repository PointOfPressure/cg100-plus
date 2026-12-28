ref: aqa C3, edexcel 3.3, ocr 4.03d, mei Pm4
group: Matrices
find: mei Pm5
find: ocr 4.03e
find: matrix transformation reflection rotation enlargement stretch shear successive transformations combined single transformation describe fully transfomation
find: describe the single transformation represented by the matrix, find the matrix that represents a rotation followed by a reflection

# Transformations in 2D

The **columns** of the matrix are where (1, 0) and (0, 1) go. To find a matrix, ask where those two points land.

## See it
```fig 112
slider A 2 -2 2 0.5 "a (top left)"
slider B 0.5 -2 2 0.5 "b (top right)"
slider C 0 -2 2 0.5 "c (bottom left)"
slider D 1 -2 2 0.5 "d (bottom right)"
view 20 4 220 108 -4.2 4.2 -2.2 2.2
axes
poly 0 0 1 0 1 1 0 1 grey fill:grey
poly 0 0 A C A+B C+D B D blue fill:blue
arrow 0 0 A C red thick
arrow 0 0 B D green thick
view
text 232 20 "(1,0) → (a, c)" red
text 232 40 "(0,1) → (b, d)" green
num 232 66 "det = " A*D-B*C 3
text 232 86 "= area of" grey
text 232 100 "the image" grey
```

## The ones to know
find: list of transformation matrices, reflection in y=x, reflection in y=-x, stretch scale factor parallel to x axis

| Matrix | Transformation |
|---|---|
| $[[1,0],[0,-1]]$ | reflection in the x-axis |
| $[[-1,0],[0,1]]$ | reflection in the y-axis |
| $[[0,1],[1,0]]$ | reflection in y = x |
| $[[0,-1],[-1,0]]$ | reflection in y = −x |
| $[[0,-1],[1,0]]$ | rotation 90° anticlockwise about O |
| $[[-1,0],[0,-1]]$ | rotation 180° about O |
| $[[k,0],[0,k]]$ | enlargement, centre O, factor k |
| $[[k,0],[0,1]]$ | stretch, factor k, parallel to the x-axis |
| $[[1,0],[0,k]]$ | stretch, factor k, parallel to the y-axis |
@ ocr mei
| Matrix | Transformation |
|---|---|
| $[[1,k],[0,1]]$ | shear, x-axis fixed, (0, 1) → (k, 1) |
| $[[1,0],[k,1]]$ | shear, y-axis fixed, (1, 0) → (1, k) |
@ all

## Any angle
find: rotation matrix cos theta -sin theta, reflection in y = x tan theta, line through the origin

Rotation through θ **anticlockwise** about O:
@ aqa edexcel ocr
$$[[cosθ,-sinθ],[sinθ,cosθ]]$$ given
@ mei
$$[[cosθ,-sinθ],[sinθ,cosθ]]$$ learn
@ aqa edexcel
Reflection in the line $y=(tan(θ))*x$:
$$[[cos2θ,sin2θ],[sin2θ,-cos2θ]]$$ given
@ all
+ Rotation has equal numbers on the diagonal and det = 1. Reflection has opposite signs on the diagonal and det = −1.

## One after the other
find: transformation A followed by B, order of matrices, combined transformation

**A first, then B is BA.** The first one stands next to the vector.
Turn 90° anticlockwise, then reflect in the x-axis:
$$[[1,0],[0,-1]][[0,-1],[1,0]]$$
$$=[[0,-1],[-1,0]]$$
A single transformation: reflection in y = −x.

## Turn and enlarge
find: rotation followed by an enlargement, power of a rotation matrix, matrix and complex number a+bi

$$[[a,-b],[b,a]]$$
is a rotation through θ and an enlargement × r, in any order: $r=√(a^2+b^2)$ and $θ=arg(a+bi)$. It does the same as multiplying x + iy by $a+bi=r*e^(iθ)$.
Its nth power: enlargement $r^n$, rotation **nθ**. The inverse: enlargement $1/r$, rotation −θ.
**Example:** a and b both 1: $r=√2$, θ = 45°. For $M^8$: enlargement $(√2)^8=16$, rotation $8×45°=360°$, so **$M^8=16I$**.

## Describe it fully
find: describe fully the transformation, marks for describing

| Say | For |
|---|---|
| the mirror line | reflection |
| angle, direction, centre O | rotation |
| centre O, scale factor | enlargement |
| direction, scale factor | stretch |

## Go on
[Find the matrix](solve:Further: Transformation to Matrix)
[What a matrix does](solve:Further: Matrices)
[3D](note:C3b)
[Invariant points and lines](note:C4)
