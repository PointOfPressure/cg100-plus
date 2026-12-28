ref: aqa F3, edexcel 6.3, ocr 4.04c, mei Pv1
group: Further Vectors
find: scalar product dot product angle between two vectors lines planes line and plane acute angle normal
find: aqa F4, edexcel 6.4, ocr 4.04d, mei Pv6 Pv10 Pv15, perpendicular vectors find the value of a, find the acute angle between the line and the plane

# Scalar Product, Angles

$$vec(a)·vec(b)=|vec(a)||vec(b)|*cosθ$$ learn
$$vec(a)·vec(b)=a_1*b_1+a_2*b_2+a_3*b_3$$
**a·b = 0** means perpendicular (a, b not 0).

## Which angle?
| Between | Use |
|---|---|
| two lines | their directions, cos θ |
| two planes | their **normals**, cos θ |
| a line and a plane | direction and normal, **sin θ** |

Take the modulus of the scalar product: that gives the **acute** angle.
```fig 104
poly 20 90 190 90 230 58 60 58 fill:blue blue
arrow 120 74 120 6 red thick
text 126 12 "n" red bold
arrow 120 74 190 14 green thick
text 196 14 "b" green bold
line 120 74 200 74 grey dash
arc 120 74 26 0 40
text 154 62 "θ"
arc 120 74 34 40 90 red
text 114 44 "90° − θ" red r
text 236 14 "With the normal"
text 236 30 "it is 90° − θ, so"
text 236 50 "sin θ ="
text 236 66 "|b·n| ÷ (|b||n|)" bold
```

## Worked example
$$vec(b)=col(1,2,2)*",  "*vec(n)=col(2,3,6)$$
1. $vec(b)·vec(n)=2+6+12=20$
2. $|vec(b)|=√(1+4+4)=3$ and $|vec(n)|=√(4+9+36)=7$
3. $20/(3×7)=20/21$
4. As two **lines**: $θ=cos^(-1)(20/21)$ = **17.8°**
5. As a line and a **plane** with normal n: $θ=sin^(-1)(20/21)$ = **72.2°**
! Giving 17.8° for the line and the plane. That is the angle with the normal.

## Perpendicular, parallel
find: find the value of p such that the vectors are perpendicular

$col(2,p,1)·col(3,-1,4)=0$ gives $6-p+4=0$, so p = 10.
**Parallel:** one is a multiple of the other.
@ aqa
The **resolved part** of a in the direction of b is $(vec(a)·vec(b))/(|vec(b)|)$ (given).
@ all

## Go on
[Work one out](solve:Further: 3D Lines and Planes)
[Vector product](note:F5)
