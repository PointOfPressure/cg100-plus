ref: aqa SB5, edexcel FS1 4.1
boards: aqa edexcel
group: Statistics: Poisson Distribution, edexcel FS1: Tests
option: Statistics, edexcel FS1
find: hypothesis test poisson mean critical region actual significance level one-tailed two-tailed p-value
find: test at the 5% level of significance whether the mean number has increased, find the critical region

# Test a Poisson Mean

One observation x, H₀: λ = λ₀. Find the probability of x **or more extreme** when H₀ is true and compare it with the significance level.

## Worked example
Mean 6 a week. After a change there are 11 in one week. Test at 5% if the mean has **increased**.
1. H₀: λ = 6, H₁: λ > 6
2. X ~ Po(6) if H₀ is true
3. P(X ≥ 11) = 1 − P(X ≤ 10) = 0.0426
4. 0.0426 < 0.05: **reject H₀**
5. There is **evidence** at the 5% level that the mean number a week has increased.
! P(X = 11). It is always the whole tail.
! "This proves …". Say "there is (in)sufficient evidence that …" and use the words of the question.

## Critical region
find: critical region poisson, actual significance level

The values that make you reject H₀.
| x | P(X ≥ x) |
|---|---|
| 10 | 0.0839 |
| **11** | **0.0426** |

Upper tail, 5%: **X ≥ 11**. Actual significance level: 0.0426.
Lower tail: the largest c with P(X ≤ c) ≤ 5%.

## Two-tailed
"Has changed": H₁: λ ≠ 6. Put **half** the level in each tail: compare the tail with 2.5%.

## Another length of time
Rate 1.5 a day, watched for 4 days: λ₀ = 6 for the test. The hypotheses may be written with either; be consistent.

## Go on
[Work one out](solve:Further: Poisson Distribution)
[Errors](note:SC1)
[Poisson](note:SB1)
