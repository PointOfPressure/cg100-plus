ref: mei Nc1
boards: mei
group: Numerical Methods
option: mei Numerical Methods
find: numerical differentiation forward difference central difference estimate gradient step length h mei Nc2
find: use the forward difference method to estimate f'(2), use the central difference method, explain which is more accurate

# Numerical Differentiation

$$f'(x)≈(f(x+h)-f(x))/h$$ given
**Forward** difference: usually first order.
$$f'(x)≈(f(x+h)-f(x-h))/(2h)$$ given
**Central** difference: usually second order.

## See it
```fig 120
slider H 0.8 0.1 1 0.1 "h"
view 20 4 230 114 0.8 3.2 0 5.4
axes "x" "y"
plot x^2/2 0.9 3.2 blue thick
line 1 0 3 4 green
line 2-0.4 2-0.4*(2+H/2) 2+H (2+H)^2/2 red
line 2-H (2-H)^2/2 2+H (2+H)^2/2 purple dash
dot 2 2 3
view
text 240 30 "green: tangent" green l
text 240 50 "red: forward" red l
text 240 70 "purple: central" purple l
```
The chord on both sides of the point is nearly parallel to the tangent.

## Worked example
$f(x)=2^x$ at x = 3. Exact 8 ln 2 = 5.5452.
With h = 0.1: forward $(2^3.1-2^3)/0.1$, central $(2^3.1-2^2.9)/0.2$.
| h | Forward | Central |
|---|---|---|
| 0.1 | 5.7419 | 5.5496 |
| 0.05 | 5.6424 | 5.5463 |
| 0.01 | 5.5644 | 5.5452 |

h ten times smaller: the forward error 10 times, the central error **100** times smaller.

## How small should h be?
find: limitation of spreadsheet accuracy h too small

Smaller h is better, until it is **too** small: then two nearly equal numbers are subtracted, and rounding errors, divided by h, take over. In a spreadsheet the estimates settle, then get worse.
+ Quote the figures on which neighbouring estimates agree.

## From a table
Only values at 1.9, 2.0, 2.1? h = 0.1:
- Forward: $(f(2.1)-f(2))/0.1$
- Central: $(f(2.1)-f(1.9))/0.2$
! Dividing the central difference by h. It is **2h**.

## Go on
[Work one out](solve:Further: dy/dx by Differences)
[Better by extrapolation](note:NU7)
