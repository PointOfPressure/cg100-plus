ref: aqa B4, edexcel 2.4, ocr 4.02k, mei Pj9
group: Complex Numbers
find: mei Pj6 Pj7 Pj10
find: ocr 4.02l
find: argand diagram modulus argument arg z mod z polar form modulus-argument form principal argument r cos theta + i sin theta quadrant
find: aqa B5 convert to modulus argument form, represent on an argand diagram, exact argument in terms of pi

# Argand Diagram, Modulus, Argument

Draw z = x + iy as the point (x, y). Its **modulus** |z| is the distance from O. Its **argument** is the angle from the positive real axis, anticlockwise, in radians.

## See it
```fig 128
slider X 3 -4 4 1 "Real part x"
slider Y 2 -3 3 1 "Imaginary part y"
view 20 10 190 122 -5.15 5.15 -3.4 3.4
axes "Re" "Im"
arrow 0 0 X Y blue thick
line X 0 X Y dash grey
line 0 Y X Y dash grey
dot X Y 4 blue
view
text 214 24 "z = x + iy" bold
num 214 48 "|z| = " sqrt(X^2+Y^2) 3
text 214 72 "z* is its reflection"
text 214 88 "in the real axis"
```

## The formulas
$$abs(z)=sqrt(x²+y²)$$ learn
$z=r(cosθ+i*sinθ)$ is the **modulus-argument form**.
r = |z| and θ is arg z, with **−π < θ ≤ π**.

## The argument, quadrant by quadrant
find: argument in second quadrant third quadrant, tan inverse gives wrong angle

Find α = arctan(|y| ÷ |x|), an acute angle. Then look where z is:

```fig 118
line 20 60 330 60
line 175 6 175 114
text 190 26 "x > 0, y > 0:  α" bold blue
text 26 26 "x < 0, y > 0:  π − α" bold blue
text 26 94 "x < 0, y < 0:  −(π − α)" bold blue
text 190 94 "x > 0, y < 0:  −α" bold blue
text 324 72 "Re" r grey
text 180 10 "Im" grey
```
! Typing arctan(y ÷ x) and stopping. It is wrong by π on the left half. **Draw it first.**

## Worked example
Write $z=-3+√3*i$ in modulus-argument form.
1. $r=√(9+3)=√12=2√3$
2. $α="arctan"(√3/3)=π/6$
3. z is top left, so $θ=π-π/6=5π/6$
4. Put them in:
**$$z=2√3*(cos(5π/6)+i*sin(5π/6))$$**

## Reflect and turn
find: reflection in the imaginary axis, reflection in the real axis, minus z star

| | The point |
|---|---|
| z* | reflected in the real axis |
| −z* | reflected in the **imaginary** axis |
| −z | turned by 180° about O |
| iz | turned by 90° anticlockwise |

## Adding on the diagram
find: represent sum and difference on argand diagram, distance between two complex numbers

z + w is the diagonal of the parallelogram on z and w. z − w is the vector **from w to z**, so |z − w| is the distance between them.

## Go on
[Work one out](solve:Further: Complex Numbers)
[Loci](note:B7)
[Multiply and divide](note:B6)
