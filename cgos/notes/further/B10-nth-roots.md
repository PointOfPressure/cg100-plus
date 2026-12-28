ref: aqa B10, edexcel 2.10, ocr 4.02r, mei Pj16
group: Complex Numbers
find: mei Pj15 Pj17
find: nth roots of a complex number cube roots fourth roots fifth roots solve z^n= regular polygon vertices roots on argand diagram
find: solve z^3 = 8i, find the five roots of, give your answers in the form r e^i theta

# nth Roots

Every number but 0 has exactly **n** nth roots. They all have modulus $root(n,r)$, their arguments are $2π/n$ apart, and on the Argand diagram they are the corners of a **regular n-sided polygon**, centre O.

## Method
1. Write the right side as $r*e^(iθ)$
2. Add 2πk to the argument: $r*e^(i(θ+2πk))$
3. Take the nth root: $r^(1/n)*e^(i(θ+2πk)/n)$
4. Use n values of k in a row, such as 0, 1, ..., n − 1. Bring arguments into −π < θ ≤ π.

## Worked example
Solve $z^3=8i$
1. $8i=8e^(iπ/2)$
2. Add 2πk, then take the cube root:
$$z=2e^(i(π/2+2πk)/3)$$
$$=2e^(i(π/6+2πk/3))$$
3. k = 0, 1, −1: arguments $π/6$, $5π/6$, $-π/2$
4. As a + bi: **$z=√3+i$**, **$z=-√3+i$**, **$z=-2i$**

```fig 130
view 100 6 218 124 -2.7 2.7 -2.7 2.7
axes "Re" "Im"
circle 0 0 43.7 dash grey
poly 1.732 1 -1.732 1 0 -2 blue
dot 1.732 1 4 red
dot -1.732 1 4 red
dot 0 -2 4 red
view
text 228 40 "√3 + i" red
text 88 40 "−√3 + i" r red
text 166 114 "−2i" red
```

## Roots of 1
The roots of $z^n=1$ are $e^(2πki/n)$ for k = 0, 1, ..., n − 1. This line is **given** in the booklet. Roots of any other number are not: learn the method.
! Giving only one root, or forgetting 2πk until after the root is taken.
+ Check: the roots of $z^n=a$ (n ≥ 2) add up to 0.

## z above and below
find: (z/(z+1))^3 = 1, equation with z on both sides, (z+1)^n = z^n

Solve $(z/(z+1))^3=1$
1. $z/(z+1)=ω$ with ω = 1, $e^(2πi/3)$ or $e^(-2πi/3)$
2. $z=ω(z+1)$, so $z=ω/(1-ω)$
3. ω = 1 gives **no** solution (z = z + 1). Two are left.
4. $|z|=|z+1|$: z is as far from 0 as from −1, so **$"Re"(z)=-1/2$**

Here
$$z=-1/2±√3/6*i$$

## Go on
[Work one out](solve:Further: Complex Equation)
[Draw the polygon](solve:Further: Regular Polygon)
[Roots of unity](note:B11)
