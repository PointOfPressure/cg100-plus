ref: aqa I5, edexcel 9.5, ocr 4.10e, mei Pc13
group: Differential Equations
find: particular integral complementary function non-homogeneous trial function f(x) polynomial exponential trigonometric mei Pc14 undetermined coefficients
find: find the general solution of d2y/dx2 - 3 dy/dx + 2y = , find a particular integral

# Particular Integrals

**y = complementary function + particular integral.** Guess a PI of the same kind as f(x), put it in, compare.
| f(x) | Try |
|---|---|
| number | p |
| ax + b | px + q |
| ax² + bx + c | $p*x^2+qx+r$ |
| $a*e^(kx)$ | $p*e^(kx)$ |
| a cos kx, or a sin kx | $p*cos(kx)+q*sin(kx)$ |

**Already in the complementary function? Multiply by x** (by x² if x times it is there too).

## Method
1. Solve with 0 on the right: the CF.
2. Choose the PI from the table. Check it is not in the CF.
3. Differentiate it twice, put it in, compare.
4. y = CF + PI.
5. **Only now** use the conditions to find A and B.
! Finding A and B from the CF alone.

## Worked example
$y''-3y'+2y=4e^(3x)$, y = 4 and $y'=9$ at x = 0
1. CF: λ = 1, 2 gives $A*e^x+B*e^(2x)$
2. PI: $y=p*e^(3x)$, so $y'=3p*e^(3x)$ and $y''=9p*e^(3x)$
3. Compare: 9p − 9p + 2p = 4, p = 2
4. $y=A*e^x+B*e^(2x)+2e^(3x)$
5. y = 4: A + B + 2 = 4
6. $y'=9$: A + 2B + 6 = 9
7. A = B = 1:
**$$y=e^x+e^(2x)+2e^(3x)$$**

## When it is in the CF
find: multiply by x, trial solution fails

| Equation | Try | PI |
|---|---|---|
| $y''-3y'+2y=e^x$ | $px*e^x$ | $-x*e^x$ |
| $y''+3y'=6$ | px | 2x |

$y''+4y=cos(2x)$: try $x(p*cos(2x)+q*sin(2x))$, the PI is $1/4*x*sin(2x)$.

The sign that you missed it: everything cancels and leaves 0 = something.

## Go on
[Work one out](solve:Further: Differential Equation)
[Complementary functions](note:I2)
