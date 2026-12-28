ref: aqa E1, edexcel 5.2, ocr 4.08c, mei Pc1
group: Further Calculus
find: improper integral infinite limit infinity undefined converge diverge limiting process integrand not defined unbounded
find: aqa E9 explain why the integral is improper, evaluate the improper integral showing the limiting process used

# Improper Integrals

An integral is improper if a limit is **±∞**, or the function is **undefined** somewhere from one limit to the other. Put a letter in that place, integrate, then let the letter tend to it.

## Infinite limit
find: integral from 0 to infinity, exponential

$$∫_0^∞ x*e^(-2x)*dx$$
1. The limit of $∫_0^t x*e^(-2x)*dx$ as t → ∞
2. By parts:
$$=[-1/2*x*e^(-2x)-1/4*e^(-2x)]_0^t$$
3. Put the ends in:
$$=-1/2*t*e^(-2t)-1/4*e^(-2t)+1/4$$
4. As t → ∞, $t*e^(-2t)→0$ and $e^(-2t)→0$:
**$$=1/4$$**
+ Write the limit line. It has its own mark, even when the answer is easy.
+ Quote: $x^k*e^(-x)→0$ as x → ∞.

@ aqa
## Prove the limit
find: prove that x^k e^-x tends to 0, show that the limit is 0

Show that $x^k*e^(-x)→0$ as x → ∞, for k > 0. Take a whole number n > k.
1. For x > 0 every term of the series of $e^x$ is positive, so $e^x>x^n/n!$
2. Turn it over and multiply by $x^k$:
$$0<x^k*e^(-x)<x^k*n!/x^n=n!/x^(n-k)$$
3. n − k > 0, so the right side → 0. What lies between has to go to 0 too.
@ all

## Undefined at an end
find: ln x between 0 and 1, 1/sqrt(x)

$$∫_0^1 ln(x)*dx$$
Improper as ln x is **not defined at x = 0**.
1. From a to 1: $[x*ln(x)-x]_a^1=-1-a*ln(a)+a$
2. As a → 0⁺, $a*ln(a)→0$ and a → 0
3. So the integral is **−1**
+ Quote: $x^k*ln(x)→0$ as x → 0⁺ (k > 0).

## Undefined in between
find: split the integral, integrand undefined in the middle

$$∫_(-1)^1 1/x^2*dx$$
It is undefined at 0. **Split it** at 0 and take two limits. Here both grow without limit, so the integral has no value.
! Putting −1 and 1 straight in. That gives −2, which can't be right: $1/x^2$ is never negative.

## Does it converge?
| Integral | Has a value when |
|---|---|
| $∫_1^∞ 1/x^p*dx$ | p > 1 |
| $∫_0^1 1/x^p*dx$ | p < 1 |
| $∫_0^∞ e^(-kx)*dx$ | k > 0 |

## Explain why it is improper
+ "The upper limit is infinite" or "ln x is not defined at x = 0". Name the **place**.

## Go on
[Work one out](solve:Further: Integral, Mean, Volume)
@ aqa edexcel
[Limits](note:D7)
@ all
