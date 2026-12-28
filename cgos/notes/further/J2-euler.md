ref: aqa J2, edexcel FP1 6.1
boards: aqa edexcel
option: edexcel FP1
group: Numerical Methods
find: Euler's step by step method improved Euler midpoint method numerical solution first order differential equation step length aqa J3 eulers
find: use Euler's method with h = 0.1 to find an approximation to y(1.2), use the improved Euler method

# Euler's Method

$dy/dx=f(x,y)$. Go along the tangent, a step h at a time:
@ aqa
$$y_(r+1)=y_r+h*f(x_r,y_r)$$ given
**Improved:** start one step back, use the slope in the **middle**.
$$y_(r+1)=y_(r-1)+2h*f(x_r,y_r)$$ given
The question may print another improved formula. Then use that one.
@ edexcel
$$y_1=y_0+h*(dy/dx)_0$$ learn
**Midpoint:** start one step back, use the slope in the **middle**.
$$y_1=y_(-1)+2h*(dy/dx)_0$$ learn
@ all

## Worked example
$dy/dx=x+y$, y = 1 at x = 0, h = 0.1
| x | y | f = x + y | next y |
|---|---|---|---|
| 0 | 1 | 1 | 1 + 0.1 × 1 |
| 0.1 | 1.1 | 1.2 | 1.1 + 0.1 × 1.2 |
| 0.2 | **1.22** | | |

## With the slope in the middle
find: improved Euler method example, two-step method

It needs **two** values to start, so the first step is plain Euler: y(0.1) = 1.1.
1. $y(0.2)=y(0)+2h*f(0.1,1.1)$
2. = 1 + 0.2 × 1.2 = **1.24**
The exact value is 1.2428: much nearer than 1.22.
! y₁ + 2h f. It starts from the value **before**, y₀.

## See it
```fig 120
view 40 6 320 110 -0.1 1.3 0.6 3.4
axes "x" "y"
plot 2*e^(x)-x-1 0 0.85 blue thick
line 0 1 0.4 1.4 0.8 2.12 red thick
dot 0 1 3
dot 0.4 1.4 3
dot 0.8 2.12 3
view
text 226 28 "exact" blue
text 236 74 "Euler, h = 0.4" red
```
The curve bends up and the tangents stay below it: Euler gives **too small** a value here.

## Marks
+ Show each x, y and f(x, y). Keep more figures than the answer asks for.
+ Better value: smaller h.
@ edexcel
## Second order
find: numerical solution second order differential equation

$$(d^2*y)/dx^2≈(y_1-2y_0+y_(-1))/h^2$$ learn
Put it into the equation at x₀ to get y₁ from y₀ and y₋₁.
@ all

## Go on
[Work one out](solve:Further: Euler's Method)
[Simpson's rule](note:J1)
