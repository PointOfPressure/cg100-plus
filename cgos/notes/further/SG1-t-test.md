ref: aqa SG1, edexcel FS2 7.1, mei SH6
boards: aqa edexcel mei
group: Statistics: Means and Tests, edexcel FS2: Estimates, Tests
option: Statistics, edexcel FS2
find: t test one sample t-distribution unknown variance small sample degrees of freedom student hypothesis test of a mean
find: test whether the mean differs from, stating any assumption you make about the distribution

# One-sample t Test

For the mean of a **normal** population when σ is **not known**: use s from the sample.
$$t=(bar(x)-μ)/(s/sqrt(n))$$
Degrees of freedom **ν = n − 1**.
The statistic is given, with its n − 1 degrees of freedom.

## z or t?
find: when to use the t distribution, normal or t

| σ | Sample | Use |
|---|---|---|
| known | any n, normal population | z |
| not known | large | z with s (or t) |
| not known | small, normal population | **t, n − 1** |

## Worked example
Bags should hold 500 g. Ten bags: mean 498.2, s = 2.5. Is the mean **less**? 5%.
1. H₀: μ = 500, H₁: μ < 500
2. The test value:
$$t=(498.2-500)/(2.5/√10)$$
**$$=-2.28$$**
3. ν = 9, critical value −1.833
4. −2.28 < −1.833: reject H₀
5. There is evidence at the 5% level that the mean mass is less than 500 g.
+ **Assumption:** the masses are normally distributed (and the sample is random).
! ν = 10. It is n − 1.

## s from the sample
find: unbiased estimate of the variance, divide by n-1

$$s^2=(∑x^2-n*bar(x)^2)/(n-1)$$
the **unbiased** estimate. On the calculator sx, not σx.

## Go on
[Work one out](solve:Further: t Test, Wilcoxon Test)
[Confidence intervals](note:SI7)
