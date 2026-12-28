ref: aqa E2, edexcel 5.1, ocr 4.08d, mei Pc2
group: Further Calculus
find: volume of revolution solid rotated through 2 pi radians 360 degrees about the x-axis y-axis parametric discs vollume
find: find the volume of the solid generated when the region R is rotated about the x-axis

# Volumes of Revolution

$$V=∫π*y^2*dx$$ learn
about the **x-axis**, x from a to b. About the **y-axis**, y from c to d:
$$V=∫π*x^2*dy$$ learn

## Why
find: derive the formula for the volume of revolution, discs, cylinders

```fig 120
view 10 6 250 114 -0.3 4.4 -2.3 2.3
axes "x" "y"
plot sqrt(x)+0.2 0.5 4 blue thick fill:blue
plot -1*sqrt(x)-0.2 0.5 4 blue
view
ell 146 60 7 38 red fill:red
label 262 30 152 34 "disc: radius y"
text 262 48 "thickness δx" red
text 262 66 "δV ≈ πy²δx" red
```
Add up the discs and let δx → 0: the sum becomes the integral.

## Worked example
The region under $y=x^2+1$, from x = 0 to 1, about the **x-axis**:
1. $V=π∫_0^1 (x^2+1)^2*dx$
2. Multiply out:
$$=π∫_0^1 (x^4+2x^2+1)*dx$$
3. Integrate, put the ends in:
**$$=π(1/5+2/3+1)=28π/15$$**

Between the curve, the y-axis and y = 3, about the **y-axis**:
1. $x^2=y-1$, y from 1 to 3
2. Integrate:
$$V=π∫_1^3 (y-1)*dy$$
$$=π[(y-1)^2/2]_1^3=2π$$
! Limits in x when you integrate with dy. Change them.
! Forgetting π, or to square y.

## Between two curves
find: region between a curve and a line rotated

$$V=∫π*(y_1^2-y_2^2)*dx$$
Outer squared minus inner squared.
! $(y_1-y_2)^2$: wrong. Subtract the volumes.
+ Under a straight line it is a cone, $1/3*πr^2*h$, or a cylinder: quicker.

## Parametric
find: volume with parametric equations x=f(t) y=g(t)

$$V=∫π*y^2*dx/dt*dt$$
$x=t^2$ and $y=2t$, t from 0 to 2:
$$V=π∫_0^2 4t^2×2t*dt$$
**$$=π[2t^4]_0^2=32π$$**
+ Change the limits to values of t.

## Go on
[Work one out](solve:Further: Integral, Mean, Volume)
[Mean value](note:E3)
@ aqa
[Surface area](note:E7)
@ all
