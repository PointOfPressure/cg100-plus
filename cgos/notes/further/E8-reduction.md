ref: aqa E8, edexcel FP2 2.1, ocr 8.06a
boards: aqa edexcel ocr
option: edexcel FP2, ocr Additional Pure
group: Further Calculus
find: reduction formula reduction formulae I_n in terms of I_(n-1) I_(n-2) integration by parts recurrence
find: show that I_n = , hence find the exact value of I_4

# Reduction Formulae

A rule that gives $I_n$ from $I_(n-1)$ or $I_(n-2)$. **Find it by parts**, then step down to an integral you can do.

## Method
1. Split: one part to differentiate that brings n down, one to integrate.
2. Integrate by parts. Put in the limits.
3. Write what is left with $I_(n-1)$ or $I_(n-2)$ (and $I_n$).
4. Collect $I_n$ on one side.

## A power times e
find: x^n e^x

$$I_n=∫_0^1 x^n*e^x*dx$$
1. $u=x^n$ and $dv/dx=e^x$
2. By parts:
$$I_n=[x^n*e^x]_0^1-n∫_0^1 x^(n-1)*e^x*dx$$
**$$=e-n*I_(n-1)$$**
3. $I_0=∫_0^1 e^x*dx=e-1$
4. Step up from it:
$$I_1=e-(e-1)=1$$
$$I_2=e-2×1=e-2$$
**$$I_3=e-3(e-2)=6-2e$$**

## A power of sin or cos
find: sin^n x cos^n x reduction formula 0 to pi/2

$$I_n=∫_0^(π/2) sin^n(x)*dx$$
1. Split $sin^n(x)=sin^(n-1)(x)×sin(x)$
2. By parts, from 0 to $π/2$:
$$I_n=[-sin^(n-1)(x)*cos(x)]+(n-1)*∫sin^(n-2)(x)*cos^2(x)*dx$$
The bracket is 0 for n ≥ 2.
3. $cos^2(x)=1-sin^2(x)$:
$$I_n=(n-1)(I_(n-2)-I_n)$$
**$$n*I_n=(n-1)*I_(n-2)$$**
4. For n = 4, with $I_0=π/2$:
$$I_4=3/4×I_2=3/4×1/2×I_0$$
**$$=3/4×1/2×π/2=3π/16$$**
+ Say which n it holds for (here n ≥ 2).

## Which split?
| Integral | First step |
|---|---|
| $x^n*e^x$ | $u=x^n$ |
| $x^n*sin(x)$ | $u=x^n$ |
| $(ln(x))^n$ | $u=(ln(x))^n$ |
| $sin^n(x)*" or "*cos^n(x)$ | take one factor off |
| $tan^n(x)$ | $tan^2(x)=sec^2(x)-1$ |
| $(1-x^2)^n$ | parts, then write x² with the bracket |
| $x^n*√(1-x)$ | parts, then write x with the bracket |

For the power of ln x the other part is 1. cos goes as sin. The one with tan needs no parts.

! Stopping before the lowest one: work out $I_0$ or $I_1$ itself.

## Go on
[Work one out](solve:Further: Reduction Formula Iₙ)
[Improper integrals](note:E1)
