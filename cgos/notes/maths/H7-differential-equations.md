ref: aqa H7, edexcel 8.7
group: aqa H: Integration, edexcel 8 Integration
find: differential equation separate the variables separable separation of variables general solution particular solution initial condition boundary dy/dx = xy
find: solve the differential equation, given that y = 2 when x = 0, find y in terms of x, giving your answer in the form y = f(x)

# Solve a Differential Equation

1. **Separate:** all y with dy on the left, all x with dx on the right.
2. Integrate both sides, **+ c on one side**.
3. Put in the known pair to find c.
4. Make y the subject, if asked.

## Worked example
find: dy/dx = xy, exponential of both sides, A = e^c

> $dy/dx=xy$ with y = 2 when x = 0 (y > 0)
1. Separate:
$$∫1/y*dy=∫x*dx$$
2. Integrate:
$$ln(y)=x^2/2+c$$
3. Put the pair in: $ln(2)=0+c$, so $c=ln(2)$
4. Undo the ln: $y=e^(x^2/2+ln(2))$
**$$y=2e^(x^2/2)$$**
+ Line 1 with **both** integral signs and dy, dx is a mark.
! $e^(x^2/2+c)$ is $A*e^(x^2/2)$, not $e^(x^2/2)+c$.
! Put c in as soon as you integrate, not at the end.

## With a k in it
find: cooling, dT/dt = -k(T - 20), find k from a second condition, newton's law of cooling

> $dT/dt=-k(T-20)$ with T = 90 at t = 0
1. Separate:
$$∫1/(T-20)*dT=∫-k*dt$$
2. Integrate: $ln(T-20)=-kt+c$
3. t = 0: c = ln 70
4. Undo the ln: **$T=20+70e^(-kt)$**
A second pair of values gives k.

## Two factors with y
find: logistic, dP/dt = P(10-P), partial fractions in a differential equation

> $dP/dt=P(10-P)$
1. Separate:
$$∫1/(P(10-P))*dP=∫1*dt$$
2. The left side needs **partial fractions**:
$$1/(P(10-P))=1/10*(1/P+1/(10-P))$$

## Separate it?
| Equation | Left | Right |
|---|---|---|
| $dy/dx=x/y$ | $y*dy$ | $x*dx$ |
| $dy/dx=e^(x-y)$ | $e^y*dy$ | $e^x*dx$ |
| $dy/dx=xy+x$ | $1/(y+1)*dy$ | $x*dx$ |
| $dy/dx=y^2$ | $1/y^2*dy$ | $dx$ |
! y and x must be **multiplied**. Factorise first when there is a sum.
@ edexcel
## Family of solution curves
find: sketch members of the family, general solution curves, family of curves

Each value of c gives one curve. The general solution is all of them, a **family**.
```fig 110
view 14 6 190 104 -3 3 -3 5
axes "x" "y"
plot x^2-2 -2.6 2.6 blue
plot x^2-1 -2.4 2.4 blue
plot x^2 -2.2 2.2 blue thick
plot x^2+1 -2 2 blue
plot x^2+2 -1.7 1.7 blue
view
math 200 6 "dy/dx=2x"
text 200 54 "y = x² + c" blue bold
text 200 78 "c = −2, −1, 0, 1, 2"
```
A condition picks the one curve that goes through that point.
@ all
## Go on
[Differential Equation](solve:Differential Equation)
[Making a differential equation](note:G6)
[What the solution means](note:H8)
