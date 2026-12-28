ref: aqa E4, edexcel 5.4, ocr 4.08f, mei Pc4
group: Further Calculus
find: partial fractions quadratic factor in the denominator ax^2+c irreducible integrate rational function (Bx+C)/(x^2+c)
find: ocr 4.05c, express in partial fractions, hence find the integral

# Quadratic Partial Fractions

A factor $x^2+c$ that doesn't factorise gets **Bx + C** on top:
$$A/(x+p)+(Bx+C)/(x^2+c)$$ learn

## Worked example
$$10/((x-1)(x^2+9))$$
1. Multiply by the bottom:
$$10=A(x^2+9)+(Bx+C)(x-1)$$
2. x = 1: 10 = 10A, so A = 1
3. x² terms: 0 = A + B, so B = −1
4. Numbers: 10 = 9A − C, so C = −1
5. Put them in:
**$$1/(x-1)-(x+1)/(x^2+9)$$**

## Integrate it
find: integrate (Bx+C)/(x^2+c), ln and arctan

1. Split the second fraction into an **x part** (ln) and a **number part** (arctan):
$$1/(x-1)-x/(x^2+9)-1/(x^2+9)$$
2. Integrate each:
**$$ln|x-1|-1/2*ln(x^2+9)-1/3*"arctan"(x/3)+c$$**

| Piece | Integral |
|---|---|
| $1/(x+p)$ | $ln\|x+p\|$ |
| $x/(x^2+c)$ | $1/2*ln(x^2+c)$ |
| $1/(x^2+a^2)$ | $1/a*"arctan"(x/a)$ |

! Only a number over $x^2+c$. Without Bx it can't be done in general.
- Top degree ≥ bottom degree: divide first.
+ Repeated factor $(x+p)^2$: use $A/(x+p)+B/(x+p)^2$.

## Go on
[Work one out](search:partial fractions)
[arctan integrals](note:E5)
[Sums of series](note:D4)
