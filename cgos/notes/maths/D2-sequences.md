ref: aqa D2, edexcel 4.2
group: aqa D: Sequences and series, edexcel 4 Sequences and series
find: sequence sequences nth term recurrence relation term to term increasing decreasing periodic period order limit converges iteration u_n+1
find: find the first four terms, show that the sequence is periodic, find the limit L, state the period, deduce the sum of the first 100 terms

# Sequences

- **nth term** $u_n=...$: put n in.
- **Recurrence relation** $u_(n+1)=f(u_n)$: each term is made from the one before. You need u₁.

| Kind | Means |
|---|---|
| increasing | $u_(n+1)>u_n " for every " n$ |
| decreasing | $u_(n+1)<u_n " for every " n$ |
| periodic | the terms repeat, **period** (order) k |
| converges | gets closer and closer to a **limit** |
Periodic: $u_(n+k)=u_n$

## Terms of a recurrence
find: work out u2 u3 u4, calculate terms, use the previous term

> $u_(n+1)=3u_n-4$ with $u_1=3$
$$u_2=3×3-4=5$$
$$u_3=3×5-4=11$$
$$u_4=3×11-4=29$$
On the calculator: 3, EXE, then 3 × Ans − 4, and EXE again and again.

## Periodic sequences
find: repeating sequence, sum of a periodic sequence, find u_100, order 2 order 3

> $u_(n+1)=6/u_n$ with $u_1=2$
2, 3, 2, 3, ... period 2.
**The 100th term:** 100 is even, so it is 3.
**Sum of 100 terms:** 50 pairs of (2 + 3) = **250**.
> $u_n=sin((nπ)/2)$
1, 0, −1, 0, 1, ... period 4.
+ Show terms until the **first one comes back**, then say "so the sequence is periodic with period 2".

## The limit
find: sequence converges to L, find the limit as n tends to infinity, fixed point

At the limit the terms stop changing, so $u_(n+1)=u_n=L$.
> $u_(n+1)=0.4u_n+9$
1. Put L for both:
$$L=0.4L+9$$
2. 0.6L = 9
3. **L = 15**

## Show it is increasing
find: prove that the sequence is increasing, show uₙ₊₁ - uₙ > 0

Work out $u_(n+1)-u_n$ and show it is **positive** for all n.
> $u_n=n/(n+1)$
$$u_(n+1)-u_n=(n+1)/(n+2)-n/(n+1)$$
$$=1/((n+1)(n+2))$$
n is positive, so this is > 0: increasing.
! Three terms going up is not a proof.

## Go on
[Sequence: p and q, Limit, Sum](solve:Sequence: p and q, Limit, Sum Sₙ)
[Iteration](note:I2)
[Search: recursion](search:recursion)
