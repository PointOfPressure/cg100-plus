ref: aqa B10, edexcel 2.10
group: aqa B: Algebra and functions, edexcel 2 Algebra and functions
find: partial fractions partial fraction decompose split repeated factor denominators find A B and C
find: express in partial fractions, express in the form A/(x-1) + B/(x+2), hence integrate, hence find the binomial expansion

# Partial Fractions

One fraction split into simpler ones. The bottom decides the form:
| Bottom | Split into |
|---|---|
| $(x+1)(x-2)$ | $A/(x+1)+B/(x-2)$ |
| $(x+1)(x-2)^2$ | $A/(x+1)+B/(x-2)+C/(x-2)^2$ |
| three brackets | A, B and C, one over each |
! A squared bracket needs **two** fractions: one over (x − 2) **and** one over (x − 2)².

## Two brackets
find: worked example partial fractions, substitute values of x, find the constants A and B

> $(7x-1)/((x+1)(x-3))$
1. Two brackets, two fractions:
$$≡A/(x+1)+B/(x-3)$$
2. Multiply by the bottom:
$$7x-1≡A(x-3)+B(x+1)$$
3. x = 3 makes A's bracket 0: 20 = 4B, so B = 5
4. x = −1: −8 = −4A, so A = 2
5. Put them in:
**$$2/(x+1)+5/(x-3)$$**
+ Show the line without fractions (step 2): it carries a mark.
Check with x = 0. Left: $(-1)/(-3)=1/3$. Right: $2-5/3=1/3$.

## A repeated bracket
find: repeated linear factor, squared term in the denominator, compare coefficients

> $(5x+1)/((x-1)^2*(x+2))$
1. The squared bracket gets two:
$$≡A/(x-1)+B/(x-1)^2+C/(x+2)$$
2. Multiply by the bottom:
$$5x+1≡A(x-1)(x+2)+B(x+2)+C(x-1)^2$$
3. x = 1: 6 = 3B, so B = 2
4. x = −2: −9 = 9C, so C = −1
5. The x² terms: 0 = A + C, so A = 1
6. Put them in:
**$$1/(x-1)+2/(x-1)^2-1/(x+2)$$**

## Top-heavy fractions
find: improper algebraic fraction, degree of the numerator, divide first

If the top's power of x is **as big as** the bottom's or bigger: divide first.
> $(x^2+3x)/((x+1)(x+2))$
1. The bottom is $x^2+3x+2$, 2 more than the top:
$$=1-2/((x+1)(x+2))$$
2. Then split the fraction.

## What it is for
- **Integrating**: each part becomes a ln, and $1/(x-2)^2$ becomes $-1/(x-2)$.
- **Binomial expansion**: expand each part, then add.

## Go on
[Partial Fractions](solve:Partial Fractions)
[Integrating with partial fractions](note:H6)
[Practise: partial fractions](practise:Partial Fractions)
