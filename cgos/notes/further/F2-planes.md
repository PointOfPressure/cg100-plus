ref: aqa F2, edexcel 6.2, ocr 4.04b, mei Pv2
group: Further Vectors
find: mei Pv3
find: equation of a plane normal vector scalar product form cartesian equation r.n = d parametric form three points
find: find the cartesian equation of the plane containing the points A B and C

# Planes

**$vec(r)·vec(n)=d$**, with n a **normal**: a vector at right angles to the plane. In Cartesian form $n_1*x+n_2*y+n_3*z=d$: the numbers before x, y, z **are** the normal.
```fig 100
poly 30 78 210 78 250 34 70 34 fill:blue blue
arrow 145 56 145 4 red thick
text 152 12 "n" red bold
dot 100 62
text 88 66 "A"
dot 190 48
text 196 44 "P"
line 100 62 190 48 grey thick
text 262 14 "AP is in the"
text 262 30 "plane: AP·n = 0,"
text 262 46 "(r − a)·n = 0"
```

## The forms
| Form | |
|---|---|
| scalar product | $vec(r)·vec(n)=d*" with "*d=vec(a)·vec(n)$ |
| Cartesian | $n_1*x+n_2*y+n_3*z=d$ |
| two directions | $vec(r)=vec(a)+s*vec(b)+t*vec(c)$ |

@ aqa
Only $vec(r)=vec(a)+s*vec(b)+t*vec(c)$ is given. **Learn $vec(r)·vec(n)=d$.**
@ edexcel
The other two are given, the Cartesian one as $n_1*x+n_2*y+n_3*z+d=0$ with $d=-vec(a)·vec(n)$. **Learn $vec(r)·vec(n)=vec(a)·vec(n)$.**
@ ocr mei
Only the Cartesian form is given, as $n_1*x+n_2*y+n_3*z+d=0$. Mind the sign: that d is $-vec(a)·vec(n)$.
@ all

## Through three points
find: plane through three points, normal from two direction vectors

A(1, 0, 2), B(3, 1, 2), C(2, 1, 4)
1. Two directions: $vec(AB)=col(2,1,0)$ and $vec(AC)=col(1,1,2)$
2. Normal:
$$vec(n)=vec(AB)×vec(AC)=col(2,-4,1)$$
3. $d=vec(a)·vec(n)=2+0+2=4$
4. **2x − 4y + z = 4**
+ Put B and C in to check: $6-4+2=4$ and $4-4+4=4$

**Without ×:** let n = (p, q, 1).
1. $vec(n)·vec(AB)=0$ gives 2p + q = 0
2. $vec(n)·vec(AC)=0$ gives p + q + 2 = 0
3. So p = 2 and q = −4.

## From s and t to Cartesian
The normal is b × c, then as above. The other way: find three points of the plane, make two directions.
+ A line lies **in** the plane if its direction is at right angles to n **and** one of its points is in the plane.
! Using a position vector as a direction.

## Go on
[Work one out](solve:Further: 3D Lines and Planes)
[Vector product](note:F5)
[Angles](note:F3)
[Three planes](note:C7)
