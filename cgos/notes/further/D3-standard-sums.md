ref: aqa D3, edexcel 4.3, ocr 4.06a, mei Ps1
group: Further Algebra and Functions
find: sum of integers squares cubes series sigma notation standard results sum from n+1 to 2n summation formulae
find: use the standard results to show that, find the sum of the series in terms of n fully factorised

# Sums of r, r² and r³

$$sum(r,r,1,n)=1/2*n(n+1)$$ learn
$$sum(r^2,r,1,n)=1/6*n(n+1)(2n+1)$$ given
$$sum(r^3,r,1,n)=1/4*n^2(n+1)^2$$ given
$∑_(r=1)^n 1$ is **n**, not 1.

## Method
1. Multiply out and split into $∑r^3$, $∑r^2$, $∑r$ and $∑1$.
2. Put the formulas in.
3. Take out the common factor **at once**: usually n(n + 1) and the fraction.
4. Tidy the last bracket and factorise it.

## Worked example
$$sum(r(r+3),r,1,n)$$
1. Split:
$$=∑_(r=1)^n r^2+3∑_(r=1)^n r$$
2. Put the formulas in:
$$=1/6*n(n+1)(2n+1)+3/2*n(n+1)$$
3. Take out $1/6*n(n+1)$:
$$=1/6*n(n+1)*((2n+1)+9)$$
4. Tidy, 2n + 10 is 2(n + 5):
**$$=1/3*n(n+1)(n+5)$$**
+ Check with n = 1: 1 × 4 = 4 and $1/3×1×2×6=4$
! Multiplying everything out to a cubic first: hard to factorise again.

## Not starting at 1
find: sum from r = n+1 to 2n, sum from 11 to 20

With S(n) for the sum from 1 to n:
$$sum(f(r),r,m,n)=S(n)-S(m-1)$$
For r(r + 3) from 11 to 20:
$$S(20)-S(10)=3500-550=2950$$
From n + 1 to 2n: S(2n) − S(n), with 2n in place of **every** n in the first.
! Taking away S(m) instead of S(m − 1).

## Go on
[Work one out](solve:Further: Sum of a Series)
[Differences](note:D4)
[Prove them by induction](note:A1)
