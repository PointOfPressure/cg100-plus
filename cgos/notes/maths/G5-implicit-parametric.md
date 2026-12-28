ref: aqa G5, edexcel 7.5
group: aqa G: Differentiation, edexcel 7 Differentiation
find: implicit differentiation parametric differentiation dy/dx in terms of t curve given by x^2 + xy + y^2 gradient of circle
find: find dy/dx in terms of x and y, find the coordinates where the tangent is parallel to the x-axis, equation of normal at the point where t = 2

# Implicit and Parametric

**Implicit** (x and y mixed): differentiate each term by x. A term with y gets **$×dy/dx$**.
| Term | Becomes |
|---|---|
| $y^2$ | $2y*dy/dx$ |
| $xy$ | $x*dy/dx+y$ |
| $sin(y)$ | $cos(y)*dy/dx$ |
xy needs the product rule.
**Parametric:**
$$dy/dx=(dy/dt)/(dx/dt)$$ learn

## Implicit: worked example
find: x^2 + xy + y^2 = 12, collect the dy/dx terms, factorise

> $x^2+xy+y^2=12$
1. Each term by x:
$$2x+(x*dy/dx+y)+2y*dy/dx=0$$
2. The terms with the derivative alone:
$$(x+2y)*dy/dx=-2x-y$$
3. Divide:
**$$dy/dx=-(2x+y)/(x+2y)$$**
At (2, 2): $-6/6=-1$, so the tangent is y = −x + 4.
! The number on the right side becomes **0**.

## Stationary and vertical
find: tangent parallel to the x-axis, parallel to the y-axis, maximum value of y

- **Tangent parallel to the x-axis:** the top is 0, so y = −2x. Put that into the curve:
$$x^2-2x^2+4x^2=12$$
x = ±2, the points are **(2, −4) and (−2, 4)**.
- **Parallel to the y-axis:** the bottom is 0: x + 2y = 0.
! 2x + y = 0 alone is not the answer. It needs the curve's equation too.

## Parametric: worked example
find: x = t^2, y = 2t, tangent at t = 2, cartesian equation of the tangent

> $x=t^2$ and $y=2t$. The tangent at t = 2.
1. Differentiate both: $dx/dt=2t$ and $dy/dt=2$
2. Divide:
$$dy/dx=2/(2t)=1/t$$
At t = 2 that is $1/2$.
3. The point: (4, 4)
4. The line: $y-4=1/2*(x-4)$
**$$y=1/2*x+2$$**
**Meets the curve again?** Put x and y in t into the line and solve for t.
**Stationary:** $dy/dt=0$ (and $dx/dt≠0$). **Vertical:** $dx/dt=0$.
! $dy/dx$ is not $dx/dt÷dy/dt$. y is on top.

## Go on
[Implicit Curve](solve:Implicit Curve)
[Parametric Curve](solve:Parametric Curve)
[Parametric equations](note:C3)
