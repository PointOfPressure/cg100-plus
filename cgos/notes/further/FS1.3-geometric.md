ref: edexcel FS1 3.1, ocr 5.02f, mei SR16
boards: edexcel ocr mei
group: Statistics: Discrete Variables, edexcel FS1: Geometric Distributions
option: edexcel FS1, ocr Statistics, mei Statistics
find: mei SR17 SR18
find: geometric distribution negative binomial distribution first success number of trials until edexcel FS1 3.2 3.3 4.2 ocr 5.02g 5.02h mei SR17 SR18 Geo(p)
find: find the probability that the first six is on the fourth throw, more than five attempts, the third success is on the tenth trial

# Geometric Distribution

X = the number of trials **up to and including the first success**. X ~ Geo(p), x = 1, 2, 3, …
$$P(X=x)=(1-p)^(x-1)*p$$ given
$$P(X>x)=(1-p)^x$$
the first x all fail.
$$"mean"=1/p$$ given
$$"variance"=(1-p)/p^2$$ given

**Conditions:** independent trials, two outcomes, the same p each time.

## Worked example
p = 0.2
- P(X = 3): $0.8^2×0.2$ = **0.128**
- P(X > 5): $0.8^5$ = **0.328**
- P(X ≤ 5) = 1 − 0.328 = **0.672**
- P(X ≥ 5): $0.8^4$ = **0.410**
- P(X ≥ x) has the power x − 1.
- Mean $1/0.2=5$, variance $0.8/0.2^2=20$

## No memory
find: given that there has been no success in the first, conditional

After a failures it starts again: P(X > a + b | X > a) = P(X > b).
@ edexcel

## Negative binomial
find: negative binomial distribution rth success

X = the trial with the **r-th** success, x = r, r + 1, …
$$P(X=x)=C(x-1,r-1)*p^r*(1-p)^(x-r)$$ given
$$"mean"=r/p$$ given
$$"variance"=(r(1-p))/p^2$$ given
r − 1 successes somewhere in the first x − 1, then a success.
Third six on the 10th throw:
$$C(9,2)*(1/6)^3*(5/6)^7$$
**$$=0.0465$$**
! ¹⁰C₃: the last trial is fixed.

## Test p
find: hypothesis test for the parameter p of a geometric distribution critical region

A **large** x speaks for a **small** p.
H₀: p = 0.3, H₁: p < 0.3, 5%. First success on trial 9:
1. P(X ≥ 9): $0.7^8=0.0576$, more than 0.05
2. Don't reject H₀.
3. Critical region: $0.7^(x-1)<0.05$, so x ≥ **10**, true size $0.7^9=0.0404$
For H₁: p > 0.3 use $P(X≤x)=1-0.7^x$.
! The wrong tail.
@ all

## Go on
[Work one out](solve:Further: First or rth Success)
[Poisson](note:SB1)
