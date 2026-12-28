ref: edexcel FS2 5.1, ocr 5.05b, mei SI1
boards: edexcel ocr mei
group: Statistics: Means and Tests, edexcel FS2: Estimates, Tests
option: edexcel FS2, ocr Statistics, mei Statistics
find: mei SI2
find: estimator unbiased estimate bias standard error sample variance n-1 divisor better estimator smaller variance mei SI2
find: find unbiased estimates of the mean and variance, show that is an unbiased estimator, which estimator is better

# Unbiased Estimates

$$bar(x)=(∑x)/n$$
$$s^2=1/(n-1)*(∑x^2-(∑x)^2/n)$$
are unbiased for μ and σ². The **standard error** of the mean is $σ/√n$, estimated by $s/√n$.
! Dividing by n. On the calculator take **sₓ**, not σₓ.
n = 10, Σx = 52, Σx² = 290:
1. Mean $52/10$ = **5.2**
2. $s^2=1/9*(290-52^2/10)$
3. $=(290-270.4)/9$ = **2.18**
@ edexcel

## Biased or not?
find: show that the estimator is unbiased, bias

Statistic :: worked out from the sample only, no unknown letters in it
T is **unbiased** for θ :: E(T) = θ
Bias :: E(T) − θ
**Better:** unbiased, and the smaller variance. For large n: Var(T) → 0.

## Worked example
find: compare two estimators variance

X₁, X₂ from a population with μ, σ²:
$$T=1/3*(X_1+2X_2)$$
1. $E(T)=1/3*(μ+2μ)=μ$: unbiased
2. Variance: the numbers squared,
$$Var(T)=1/9*(σ^2+4σ^2)=(5σ^2)/9$$
3. The mean $1/2*(X_1+X_2)$ has $σ^2/2$, less than $(5σ^2)/9$: **the mean is better**.
- Var(2X) = 4Var(X), not 2Var(X).

## Largest value
find: continuous uniform on 0 to theta maximum of a sample

X uniform on [0, θ], M the largest of n:
1. $P(M≤m)=(m/θ)^n$
2. $E(M)=(nθ)/(n+1)$: too small, biased
3. **$(n+1)/n*M$** is unbiased.
Also 2 × the sample mean is unbiased, with a larger variance (for n > 1).
@ all

## Go on
[Work one out](solve:Further: Estimators, Bias)
[Central limit theorem](note:FS1 5.1)
[Confidence interval](note:SI7)
