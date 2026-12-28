ref: aqa A1, edexcel 1.1, ocr 4.01, mei Pp4
group: Proof
find: mei Pp5
find: ocr 4.01a, ocr 4.01b, ocr 8.01b
find: induction inductive proof by induction prove by induction base case assume true for n=k hypothesis conclusion inducton indution
find: prove that for all positive integers n, prove by mathematical induction

# Proof by Induction

Show it is true for the **first** value. Show that **if** it is true for n = k, it is true for n = k + 1. Then it is true for every n after the first.

## The four steps
find: layout of an induction proof, what to write, concluding statement, final mark

1. **Base case.** Put n = 1 into both sides and show they are equal.
2. **Assume** it is true for n = k. Write the statement out with k.
3. **Prove** it for n = k + 1, using the assumption.
4. **Conclude:** "If true for n = k, it is true for n = k + 1. It is true for n = 1, so by induction it is true for all integers n ≥ 1."
+ Write the line you are aiming for (n = k + 1) at the side first.
+ Say where you use the assumption.
! Leaving out "if ... then" in step 4. That sentence is a mark.
! Starting from what you want to prove and ending at 0 = 0.

## Sums of a series
find: prove by induction that the sum of the series, sigma, summation

Add the **next term** to the sum to k.
Prove that
$$∑_(r=1)^n r(3r-1)=n^2*(n+1)$$
1. n = 1: left 1 × 2 = 2, right 1² × 2 = 2. True.
2. Assume the sum to k is $k^2*(k+1)$
3. Next term, r = k + 1: $(k+1)(3k+2)$
4. Add it:
$$∑_(r=1)^(k+1) r(3r-1)=k^2*(k+1)+(k+1)(3k+2)$$
$$=(k+1)(k^2+3k+2)$$
$$=(k+1)^2*(k+2)$$
5. This is $n^2*(n+1)$ with n = k + 1. Conclude.
+ Take out the common factor (k + 1) before expanding anything.

## Divisibility
find: prove that is divisible by, multiple of, factor of, for all n

Write f(k + 1) as a number times f(k) plus a multiple of the divisor.
Prove that $f(n)=3^(2n)+7$ is divisible by 8.
1. f(1) = 9 + 7 = 16, that is 8 × 2. True.
2. Assume $f(k)=3^(2k)+7$ is divisible by 8.
3. $f(k+1)=3^(2k+2)+7=9×3^(2k)+7$
4. Take away:
$$f(k+1)-f(k)=8×3^(2k)$$
$$f(k+1)=f(k)+8×3^(2k)$$
5. Both parts are divisible by 8. Conclude.
+ f(k + 1) − f(k) is the usual start. If it doesn't work, try f(k + 1) − m f(k), with m one of the bases.

## Powers of a matrix
find: prove by induction matrix M^n, power of a matrix

Use $M^(k+1)=M^k*M$ and multiply out.
Prove that $[[2,0],[1,1]]^n=[[2^n,0],[2^n-1,1]]$
1. n = 1: the right side is M. True.
2. Assume it for n = k.
3. $[[2^k,0],[2^k-1,1]][[2,0],[1,1]]$
4. Top left: $2×2^k=2^(k+1)$
5. Bottom left: $2(2^k-1)+1=2^(k+1)-1$
6. The right column stays 0 and 1. This is the statement for k + 1. Conclude.

## Sequences and derivatives
find: recurrence relation induction u_n+1, nth derivative, d^n y / dx^n

**Sequence:** put the formula for uₖ into the rule for the next term.
$u_1=2$ and $u_(n+1)=3u_n-2$. Prove $u_n=3^(n-1)+1$
1. n = 1: $3^0+1=2$. True.
2. Assume $u_k=3^(k-1)+1$
3. Into the rule:
$$u_(k+1)=3(3^(k-1)+1)-2$$
$$=3^k+3-2=3^k+1$$
4. Conclude.

**Derivative:** differentiate the kth derivative once more. For $y=x*e^x$ prove that the nth is $(x+n)*e^x$
1. n = 1: $e^x+x*e^x=(x+1)*e^x$. True.
2. Assume the kth is $(x+k)*e^x$
3. Differentiate:
$$e^x+(x+k)*e^x=(x+k+1)*e^x$$
4. Conclude.
@ ocr

## Inequalities
find: prove by induction inequality greater than less than

Prove $3^n>4n$ for integers n ≥ 2.
1. n = 2: 9 > 8. True.
2. Assume $3^k>4k$, with k ≥ 2.
3. $3^(k+1)=3×3^k>12k$, and $12k=4k+8k$
4. 8k > 4, so $3^(k+1)>4k+4$, that is $4(k+1)$. Conclude.
@ all

## Go on
[Work one out: a sum](solve:Further: Induction, Sum)
[Work one out: divisible by](solve:Further: Induction, Divisible)
[Work one out: a matrix](solve:Further: Induction, Matrix)
[Work one out: a sequence](solve:Further: Induction, Sequence)
[Work one out: a derivative](solve:Further: Induction, Derivative)
