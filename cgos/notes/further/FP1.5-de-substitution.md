ref: edexcel FP1 3.2
boards: edexcel
group: FP1: Differential Equations, Numerical
option: edexcel FP1
find: differential equation reducible by a substitution y = vx homogeneous bernoulli z = 1/y x = e^u euler cauchy transform the differential equation
find: show that the substitution transforms the differential equation into, hence find the general solution

# DE by a Substitution

The question gives the substitution. Three jobs: change the **derivatives**, solve the easier equation, change **back**.

## The derivatives
find: dy/dx when y = vx, d2y/dx2 with x = e^u

| Substitution | $dy/dx$ |
|---|---|
| y = vx | $v+x*dv/dx$ |
| $z=1/y$ | $-1/z^2*dz/dx$ |
| $z=y^2$ | $1/(2y)*dz/dx$ |
| v = x + y | $dv/dx-1$ |
| $x=e^u$ | $1/x*dy/du$ |

For $x=e^u$ also
$$x^2*d^2y/dx^2=d^2y/du^2-dy/du$$
- With $x=e^u$, $y''$ isn't just $1/x^2*d^2y/du^2$. Differentiate $1/x*dy/du$ as a product.

## y = vx
find: homogeneous equation

$$xy*dy/dx=x^2+y^2$$
1. $dy/dx=x/y+y/x=1/v+v$
2. Put y = vx in:
$$v+x*dv/dx=1/v+v$$
$$v*dv/dx=1/x$$
3. Integrate: $1/2*v^2=ln(x)+c$ (x > 0)
4. $v=y/x$:
**$$y^2=2x^2*(ln(x)+c)$$**

## z = 1/y
find: bernoulli equation

$$dy/dx+y=x*y^2$$
1. $y=1/z$, so
$$-1/z^2*dz/dx+1/z=x/z^2$$
2. Times $-z^2$:
$$dz/dx-z=-x$$
Integrating factor $e^(-x)$.
3. $z=x+1+C*e^x$
4. Turn it over:
**$$y=1/(x+1+C*e^x)$$**

## x = e^u
find: x^2 y'' + a x y' + b y

$$x^2*y''-2x*y'+2y=0$$
1. Put both derivatives in:
$$d^2y/du^2-dy/du-2*dy/du+2y=0$$
2. $m^2-3m+2=0$, so m = 1 or 2
3. $y=A*e^u+B*e^(2u)$ = **$Ax+Bx^2$**
+ End in the letters of the question: no v, z or u left.

## Go on
[Work one out](solve:Further: DE by a Substitution)
[Integrating factor](note:I1)
[Second order](note:I2)
