ref: aqa I1, edexcel 9.1, ocr 4.10c, mei Pc8
group: Differential Equations
find: integrating factor first order linear differential equation dy/dx + P(x) y = Q(x) general solution particular solution mei Pc9 Pc10 IF method
find: solve the differential equation given that y = when x =, find the general solution

# Integrating Factor

For **$dy/dx+P(x)*y=Q(x)$** multiply everything by
$$I=e^(∫P*dx)$$ learn
Then the left side is the derivative of **Iy**, so $Iy=∫IQ*dx$.

## Method
1. Divide until $dy/dx$ stands alone. Read off P with its **sign**.
2. $I=e^(∫P*dx)$. No + c here.
3. Write $d/dx*(Iy)=IQ$
4. Integrate the right side, **+ c**.
5. Divide by I. Every term, also c.
6. Put the given values in for c.

## Worked example
$$x*dy/dx+2y=x^2$$
with y = 1 at x = 1
1. Divide by x:
$$dy/dx+2/x*y=x$$
2. $I=e^(2ln(x))=x^2$
3. Multiply by I:
$$d/dx*(x^2*y)=x^3$$
4. Integrate: $x^2*y=x^4/4+c$
5. Divide by x²: $y=x^2/4+c/x^2$
6. x = 1, y = 1: $1=1/4+c$, so $c=3/4$
**$$y=x^2/4+3/(4x^2)$$**
- $e^(2ln(x))$ is x², not 2x: bring the 2 inside, ln x².
! + c added at the end, after dividing. It becomes $c/x^2$.

@ edexcel
## Family of solution curves
find: sketch members of the family of solution curves

Each c gives one curve. Sketch a few: c = 0, some positive, some negative. $dy/dx+y=1$ has $y=1+c*e^(-x)$.
```fig 120
view 60 4 300 112 -1.2 4 -1.6 3.6
axes "x" "y"
plot 1+2*e^(-x) -0.26 4 blue thick
plot 1+e^(-x) -0.95 4 blue thick
plot 1 -1.2 4 red thick
plot 1-e^(-x) -0.95 4 green thick
plot 1-2*e^(-x) -0.26 4 green thick
view
text 312 20 "c = 2, 1" blue
text 312 56 "c = 0" red
text 312 102 "c = −1, −2" green
```
+ Mark what they share: here the asymptote y = 1. Two curves of the family never cross.
@ all

## Useful factors
find: integrating factor sec x, cos x, e^(ln)

| P | I |
|---|---|
| k | $e^(kx)$ |
| $n/x$ | $x^n$ |
| $-1/x$ | $1/x$ |
| tan x | sec x |
| cot x | sin x |
| 2x | $e^(x^2)$ |

@ aqa
## After a substitution
find: use the substitution to transform the differential equation, non-linear equation

The question gives it. Differentiate it, replace y and $dy/dx$, and the equation becomes linear.
$$dy/dx+y/x=y^2$$
with $z=1/y$
1. Differentiate z:
$$dz/dx=-1/y^2*dy/dx$$
2. Divide the equation by −y²:
$$dz/dx-z/x=-1$$
3. $I=1/x$:
$$d/dx*(z/x)=-1/x$$
4. Integrate: $z/x=c-ln(x)$, so $z=x(c-ln(x))$
5. Back to y:
**$$y=1/(x(c-ln(x)))$$**
! Stopping at z. The answer is y.
@ all

## When is it the way?
find: which method to solve differential equation, separate variables

If you can write $dy/dx=f(x)*g(y)$, separate the variables. If it is **linear** in y (no y², no sin y) and not separable: integrating factor.

## Go on
[Work one out](solve:Further: Differential Equation)
[Second order](note:I2)
[Tanks and falling bodies](note:I3)
