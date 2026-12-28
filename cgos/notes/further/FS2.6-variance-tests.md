ref: edexcel FS2 6.1
boards: edexcel
group: FS2: Estimates, Tests
option: edexcel FS2
find: test for variance chi-squared confidence interval for the variance F-test F distribution two variances equal edexcel FS2 6.2 ratio
find: test whether the variances are equal, find a 95% confidence interval for the variance

# Tests of Variances

For a **normal** population
$$((n-1)S^2)/σ^2$$
has the **χ²** distribution with n − 1 degrees of freedom. For two normal populations with the same variance
$$S_1^2/S_2^2$$
has the **F** distribution with n₁ − 1 and n₂ − 1.

## Interval for σ²
find: confidence interval for population variance standard deviation

n = 10, s² = 4.2, 95%:
1. χ² with 9: 2.700 below, 19.023 above (2.5% each)
2. 9 × 4.2 = 37.8
3. $37.8/19.023$ = **1.99**
4. $37.8/2.700$ = **14.0**
- The larger χ² gives the **lower** end.
For σ take the roots: 1.41 to 3.74. It isn't symmetric about s².

## Test one variance
H₀: σ² = 2, H₁: σ² > 2: $37.8/2$ = **18.9**, 5%: 16.919. Reject H₀.

## F test
find: larger variance on top, degrees of freedom order

1. H₀: σ₁² = σ₂², H₁: ≠
2. F = **larger s² ÷ smaller s²**
3. Degrees of freedom: **top one first**.
4. Two-tailed at 10%: the 5% table.
s² = 9.6 (n = 9) and 3.1 (n = 11):
$F=9.6/3.1$ = **3.10**
F with 8 and 10 at 5%: 3.07. Reject at the 10% level: the variances differ.
! The 5% table for a two-tailed 5% test. It needs 2½%.
Lower point: 1 ÷ (upper point with the two numbers swapped).

## Go on
[Work one out](solve:Further: Variance, F Test)
[Two means](note:FS2 5.4)
