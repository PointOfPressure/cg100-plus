ref: edexcel FS1 2.2, ocr 5.02d, mei SR10
boards: edexcel ocr mei
group: Statistics: Discrete Variables, edexcel FS1: Poisson, Binomial
option: edexcel FS1, ocr Statistics, mei Statistics
find: binomial distribution mean np variance np(1-p) conditions B(n,p) Normal distribution model mei SR28 SR29 edexcel FS1 2.3
find: state the conditions for a binomial distribution, find the mean and variance of X

# Binomial, Normal

X ~ B(n, p): how many successes in n tries.
> P(X = r) = ⁿCᵣ × $p^r*(1-p)^(n-r)$
> **Mean np, variance np(1 − p)**

## Conditions
+ a **fixed** number n of tries
+ **two** outcomes each time
+ the same p every time
+ tries **independent**
In context: "whether one seed grows doesn't change the chance of another".

## Worked example
find: at least one binomial

B(20, 0.15): mean 3, variance 2.55, SD 1.60.
P(X ≥ 1): $1-0.85^20$ = **0.961**

## Why np?
find: prove the mean and variance of the binomial distribution

X = X₁ + X₂ + … + Xₙ, each Xᵢ is 1 with probability p, else 0.
1. $E(X_i)=p$ and $E(X_i^2)=p$, so
$$Var(X_i)=p-p^2=p(1-p)$$
2. Means add: E(X) = np
3. **Independent**, so variances add: Var(X) = np(1 − p)

## Which model?
| Counting | Model |
|---|---|
| successes in n tries | binomial |
| events in a time or space | Poisson |
| tries until the first success | geometric |
| a measurement, symmetric, bell-shaped | Normal |

n large and p small: the binomial is nearly Poisson with mean np (then np ≈ np(1 − p)).

## Go on
[Poisson](note:SB1)
[Geometric](note:FS1 3.1)
[Sums of Normals](note:SD8)
