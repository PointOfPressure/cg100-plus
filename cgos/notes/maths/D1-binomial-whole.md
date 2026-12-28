ref: aqa D1, edexcel 4.1
group: aqa D: Sequences and series, edexcel 4 Sequences and series
find: binomial expansion expand ascending powers of x coefficient factorial nCr pascal's triangle positive integer power binomal
find: find the first three terms, find the coefficient of x^3, find the value of k, term independent of x, constant term

# Binomial: Whole Number Power

**$$(a+b)^n=a^n+col(n,1)*a^(n-1)*b+col(n,2)*a^(n-2)*b^2+...+b^n$$**
Each term is a number, the first to a power, the second to a power:
**$$col(n,r)*a^(n-r)*b^r$$**
The two powers always add to n.
$$nCr=n!/(r!*(n-r)!)$$ given
$n!=n×(n-1)×...×1$, and 0! = 1. $col(n,r)$, ⁿCᵣ and nCr all mean the same.

## Expand a bracket
find: find in ascending powers of x up to and including the term in x^2, first four terms

> First three terms of $(2-3x)^5$
| Term | Work out | |
|---|---|---|
| 1st | $2^5$ | $32$ |
| 2nd | $5×2^4×(-3x)$ | $-240x$ |
| 3rd | $10×2^3×(-3x)^2$ | $720x^2$ |
**$$32-240x+720x^2$$**
! Put the whole second part in brackets: $(-3x)^2$ is $9x^2$, not $-3x^2$.
The numbers 1, 5, 10 are ⁵C₀, ⁵C₁, ⁵C₂. Pascal's triangle gives them too.

## One term only
find: coefficient of x^4, only one term needed, constant term, term independent of x

**The coefficient of x³ in** $(1+2x)^8$:
**$$"⁸C₃"×2^3=56×8=448$$**
**The constant term in** $(x+2/x)^6$: the powers of x must cancel.
1. Any term:
$$col(6,r)*x^(6-r)*(2/x)^r$$
2. x has the power 6 − 2r. That is 0 for r = 3.
**$$"⁶C₃"×2^3=20×8=160$$**
! "Coefficient" is the number only. "Term" has the x.

## Two brackets
find: (1+x)(2-x)^5, coefficient in a product, expand and multiply

> Coefficient of x² in $(3+x)(1+2x)^5$
1. Expand the second bracket:
$$(1+2x)^5=1+10x+40x^2+...$$
2. The ways to make x²: 3 × 40 and 1 × 10
3. Add them: **130**

## Find a letter
find: given that the coefficient of x^2 is 90 find k, find the values of n and a

> The coefficient of x² in $(1+kx)^6$ is 135. Find k.
1. ⁶C₂ is 15:
$$15k^2=135$$
2. k² = 9, so **k = 3 or k = −3**. Look for a word such as "positive".
To find n:
$$col(n,2)=(n(n-1))/2$$

## Use it for a number
find: use your expansion to estimate 1.02^10, approximate value

To get $2.03^5$ from $(2+3x)^5$: 3x = 0.03, so x = 0.01. Put that x into your terms.
The link to probability: P(X = r) for B(n, p) is one term of $(q+p)^n$, with $q=1-p$.

## Go on
[Binomial Expansion](solve:Binomial Expansion)
[Binomial: One Coefficient, Find k](solve:Binomial: One Coefficient, Find k)
[Power negative or a fraction](note:D1b)
[Practise: binomial](practise:Binomial Expansion)
