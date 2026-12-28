ref: aqa SD6, edexcel FS2 2.2, ocr 5.03e, mei SR24
group: Statistics: Continuous Variables, edexcel FS2: Continuous Variables
option: Statistics, edexcel FS2
find: mei SR25 SR26
find: cumulative distribution function cdf F(x) relationship between f(x) and F(x) piecewise ocr 5.03f 5.03g percentile
find: find the cumulative distribution function of X, specify F(x) fully for all values of x, find the pdf from the cdf

# Cumulative F(x)

**F(x) = P(X ≤ x)**: the area up to x.
$$F(x)=∫f(t)*dt$$
from the start to x, and back:
$$f(x)=dF/dx$$
F goes from 0 to 1 and never falls.

## Worked example, two pieces
$f(x)=x/4$ for 0 ≤ x ≤ 2, $1/2$ for 2 < x ≤ 3.
1. 0 ≤ x ≤ 2:
$$∫_0^x t/4*dt=x^2/8$$
2. 2 < x ≤ 3: start from **$F(2)=1/2$**
$$1/2+∫_2^x 1/2*dt=1/2+1/2*(x-2)$$
$$=1/2*x-1/2$$
3. Check F(3) = 1

| x | F(x) |
|---|---|
| x < 0 | 0 |
| 0 ≤ x ≤ 2 | $x^2/8$ |
| 2 < x ≤ 3 | $1/2*x-1/2$ |
| x > 3 | 1 |

+ Write **all** rows, also 0 and 1.
! Starting the second piece at 0. It starts at F(2).

## Use it
find: median from F(x), percentiles

| Want | Do |
|---|---|
| P(a < X ≤ b) | F(b) − F(a) |
| P(X > a) | 1 − F(a) |
| median | F(m) = 0.5 |
| 90th percentile | F(p) = 0.9 |

Upper quartile: $1/2*x-1/2=3/4$, x = 2.5.

## From F to f
Differentiate each piece. "Verify that the median is between 1.5 and 1.6": F(1.5) < 0.5 < F(1.6).
@ edexcel ocr mei

## A function of X
find: distribution of Y = X^2, find the pdf of Y

Go through F, never put it into f:
X has $f(x)=3/8*x^2$ on 0 to 2, so $F(x)=x^3/8$. Y = X².
1. $G(y)=P(X^2≤y)=P(X≤√y)$
2. $=F(√y)=(√y)^3/8=y^(3/2)/8$
3. Differentiate:
**$$g(y)=3/16*√y$$**
for 0 ≤ y ≤ 4
+ Give the new range of y.
@ all

## Go on
[Work one out](solve:Further: pdf f(x), cdf F(x))
[Densities](note:SD1)
