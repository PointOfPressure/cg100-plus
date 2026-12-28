ref: aqa H2, edexcel 8.2
group: aqa H: Integration, edexcel 8 Integration
find: integrals table integrate x^n 1/x e^kx sin kx cos kx sec squared ln sin squared cos squared tan squared trig identities before integrating
find: find the integral, integrate root x, integrate (2x+1)^5, integrate sin^2 x, integrate 1/(2x+3)

# Standard Integrals

| $f(x)$ | $∫f(x)*dx$ | |
|---|---|---|
| $x^n$ | $x^(n+1)/(n+1)$ | learn |
| $1/x$ | $ln\|x\|$ | learn |
| $e^(kx)$ | $e^(kx)/k$ | learn |
| $sin(kx)$ | $-cos(kx)/k$ | learn |
| $cos(kx)$ | $sin(kx)/k$ | learn |
| $tan(x)$ | $ln\|sec(x)\|$ | given |
| $cot(x)$ | $ln\|sin(x)\|$ | given |
Each one **+ c**. The first is for n not −1.
Divide by k, not times k. And **−cos** for sin.
@ edexcel
The booklet also has sec² kx, sec kx, cosec kx, and tan and cot with kx.
@ all

## Powers of x
find: rewrite roots and fractions, expand brackets first, split the fraction

**Write every term as** $ax^n$. **Add 1 to the power, divide by the new power.**
| $f(x)$ | Write | Integral |
|---|---|---|
| $6x^2$ | | $2x^3$ |
| $√x$ | $x^(1/2)$ | $2/3*x^(3/2)$ |
| $4/x^2$ | $4x^(-2)$ | $-4/x$ |
| $(x+1)/x$ | $1+1/x$ | $x+ln\|x\|$ |
| $5$ | | $5x$ |

## A bracket ax + b inside
find: linear inside, integrate (ax+b)^n, integrate 1/(ax+b), reverse chain rule

**Integrate the outside, then divide by a.**
| $f(x)$ | Integral |
|---|---|
| $(2x+1)^5$ | $(2x+1)^6/12$ |
| $1/(3x+2)$ | $1/3*ln\|3x+2\|$ |
| $e^(5x-1)$ | $e^(5x-1)/5$ |
| $1/(2x+1)^2$ | $-1/(2(2x+1))$ |
! Only when the inside is a straight line ax + b. Not for x² + 1.

## f'(x)/f(x) and friends
find: top is the derivative of the bottom, ln of the bottom, integrate by recognition, x/(x^2+1)

**$$∫f'(x)/f(x)*dx=ln|f(x)|+c$$**
@ aqa
This one is in the booklet.
@ edexcel
This one is **not** in the booklet: learn it.
@ all

**The top is half of the derivative of the bottom:**
$$∫x/(x^2+1)*dx=1/2*ln(x^2+1)+c$$
**Guess the bracket to the next power**, differentiate it, mend the number in front:
$$∫x(x^2+1)^3*dx=(x^2+1)^4/8+c$$
$$∫sin^4(x)*cos(x)*dx=sin^5(x)/5+c$$

## Trig squares and products
find: integrate sin squared x, cos squared, tan squared, sin x cos x, sin 3x cos 2x, use a double angle formula, sec squared

| Integral of | First write | Answer |
|---|---|---|
| $sin^2(x)$ | $1/2*(1-cos(2x))$ | $x/2-sin(2x)/4$ |
| $cos^2(x)$ | $1/2*(1+cos(2x))$ | $x/2+sin(2x)/4$ |
| $tan^2(x)$ | $sec^2(x)-1$ | $tan(x)-x$ |
| $sin(x)*cos(x)$ | $1/2*sin(2x)$ | $-cos(2x)/4$ |
$sec^2(kx)$ integrates to $tan(kx)/k$.
For $sin^3(x)$ write $sin(x)*(1-cos^2(x))$. It gives $-cos(x)+cos^3(x)/3$.
! $sin^2(x)$ does **not** integrate to $sin^3(x)/3$.

## Go on
[Substitution and by parts](note:H5)
[Partial fractions](note:H6)
[Search: integral](search:integral)
