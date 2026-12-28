ref: aqa D1b, edexcel 4.1b
group: aqa D: Sequences and series, edexcel 4 Sequences and series
find: binomial expansion negative power fractional power rational n validity valid for range of values of x approximation general binomial
find: state the range of values of x for which the expansion is valid, find an approximation to root, up to and including the term in x^2

# Binomial: Any Power

**$(1+x)^n$** is
$$1+n*x+(n(n-1))/2*x^2+...$$ given
For n negative or a fraction. It never ends, and works only for **|x| < 1**.
! It must start with **1**. For $(a+bx)^n$ take a out first:
$$(a+b*x)^n=a^n(1+(b*x)/a)^n$$ learn
**Valid** for $abs((bx)/a)<1$, so $|x|<abs(a/b)$.

## Worked example
find: (4+x)^(1/2), square root expansion, take out a factor, expand 1/(2-x)^2

> $(4-3x)^(1/2)$, up to x²
1. Take 4 out:
$$=4^(1/2)*(1-(3x)/4)^(1/2)$$
$$=2(1-(3x)/4)^(1/2)$$
2. $n=1/2$, and "x" is $-(3x)/4$:
$$=2(1+1/2*(-(3x)/4)+(1/2*(-1/2))/2*(-(3x)/4)^2)$$
3. Work out each term:
$$=2(1-(3x)/8-(9x^2)/128)$$
4. Times 2:
**$$=2-(3x)/4-(9x^2)/64$$**
5. Valid for $abs((3x)/4)<1$, so **$|x|<4/3$**
+ Write step 2 with the brackets. That is where the method mark is.
! 4 comes out as $4^(1/2)=2$, not as 4.

## Change the form first
| Printed | Use |
|---|---|
| $1/(1+2x)$ | $(1+2x)^(-1)$ |
| $√(1-x)$ | $(1-x)^(1/2)$ |
| $1/(2+x)^2$ | $(2+x)^(-2)$ |
| $(1+x)/√(1-2x)$ | $(1+x)(1-2x)^(-1/2)$ |

## With partial fractions
find: hence find the binomial expansion of f(x), sum of two expansions, common range of validity

Split the fraction, expand each part, add the terms.
**Valid** where **both** are: the **smaller** range. $|x|<1/2$ and |x| < 3 together: $|x|<1/2$.

## Approximate a number
find: use a suitable value of x to find an approximation, explain why it is not valid when x =, percentage error

> From above: $√3.97$ is $(4-3x)^(1/2)$ with x = 0.01.
$$2-0.0075-0.0000140625=1.9924859$$
- Choose the x that makes the bracket the number you want, and check that it is in the valid range.
+ "Why can't x = 2 be used?" Because |2| is not less than $4/3$, so the expansion is **not valid** (it doesn't converge).
- Closer: use more terms, or a smaller x.

## Go on
[Binomial Expansion](solve:Binomial Expansion)
[Partial Fractions](solve:Partial Fractions)
[Percentage Error](solve:Percentage Error)
