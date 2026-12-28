ref: aqa B11, edexcel 2.11, ocr 4.02s, mei Pj20
group: Complex Numbers
find: mei Pj19
find: roots of unity omega cube root of unity sum of roots is zero equilateral triangle square hexagon vertices rotate vertex polygon geometry
find: 1 + omega + omega^2 = 0, find the other vertices of the regular polygon, triangle is equilateral

# Roots of Unity

The n roots of $z^n=1$ are 1, ω, ω², ..., $ω^(n-1)$ with $ω=e^(2πi/n)$. They **add up to 0**, and $ω^n=1$.

$$1+ω+ω²+...+ω^(n-1)=0$$ learn
**Why:** it is a geometric series with sum $(ω^n-1)/(ω-1)$, and $ω^n-1=0$ while ω ≠ 1.

## Simplifying with ω
find: evaluate (1+omega)(1+omega^2), simplify expression in omega

For cube roots, $ω^3=1$ and $1+ω+ω^2=0$. Any higher power comes down by taking off 3s, and $1+ω=-ω^2$.
Example:
$$(1+ω)(1+ω^2)=1+ω+ω^2+ω^3$$
**$$=0+1=1$$**

## Corners of a polygon
find: centre and one vertex given, find the other vertices of a square, equilateral triangle on argand diagram

Turn the arrow **from the centre c** to the known corner v. The other corners are
$$c+(v-c)ω^k$$ learn
```fig 132
view 90 8 230 126 -2.2 4.2 -1.9 3.5
axes "Re" "Im"
poly 3 1 0 2.732 0 -0.732 blue
dot 1 1 3 grey
arrow 1 1 3 1 red thick
step 2-
arrow 1 1 0 2.732 green thick
step 3
arrow 1 1 0 -0.732 purple thick
step 1
cap Equilateral triangle, centre 1 + i, one corner 3 + i. The arrow is **2**.
step 2
cap Turn by 120°: 2ω = −1 + √3 i. Add the centre: **(1 + √3)i**
step 3
cap Again: 2ω² = −1 − √3 i. Add the centre: **(1 − √3)i**
```
! Multiplying the corner itself by ω. That turns it about O, not about the centre.
A square uses i (a quarter turn): corners $c+(v-c)*i$, $c-(v-c)$, $c-(v-c)*i$.

## Show that a triangle is equilateral
find: prove that the triangle is equilateral

Take the two sides that start at the **same corner** a. Show that $c-a=(b-a)*e^(iπ/3)$, or with $e^(-iπ/3)$: same length, 60° apart.
! Sides taken round the triangle, b − a and c − b. They are 120° apart as arrows.

## Go on
[Draw a polygon](solve:Further: Regular Polygon)
[nth roots](note:B10)
