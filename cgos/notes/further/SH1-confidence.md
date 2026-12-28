ref: aqa SH1, edexcel FS2 5.3, ocr 5.05d, mei SI7
group: Statistics: Means and Tests, edexcel FS2: Estimates, Tests
option: Statistics, edexcel FS2
find: mei SI8 SI9 SI12 SI13 SR32
find: confidence interval for the mean 95% 90% 99% normal known variance large sample t distribution small sample width aqa SH2 SH3 SH4 edexcel FS2 5.2 5.5 7.1 mei SI8 SI12
find: construct a 95% confidence interval for the mean, comment on the claim that the mean is, find the smallest sample size

# Confidence Intervals

$$bar(x)±z*σ/sqrt(n)$$
| | 90% | 95% | 99% |
|---|---|---|---|
| z | 1.645 | 1.960 | 2.576 |

@ aqa
Not given as it stands: it comes from the distribution of the sample mean, which is.
@ all

## Which one?
| σ | Sample | Use |
|---|---|---|
| known | normal population | z, σ |
| not known | large | z, s in place of σ |
| not known | small, normal population | **t with n − 1**, s |

## Worked examples
find: confidence interval with t distribution example

**z:** mean 52.3, σ = 6, n = 36, 95%:
1. $σ/√n=6/6=1$
2. 52.3 ± 1.96 × 1 = **(50.3, 54.3)**

**t:** mean 12.4, s = 1.5, n = 8, 95%, ν = 7, t = 2.365:
1. $s/√n=1.5/√8=0.530$
2. 12.4 ± 2.365 × 0.530 = **(11.1, 13.7)**
@ aqa
+ 95% means 2.5% in each tail: look for **0.975** in the table of t. Its last row, ν = ∞, has the values of z.
@ edexcel
+ 95% means 2.5% in each tail: look for **0.025** in the table of t.
@ mei
+ 95% leaves 5% for both tails together: look for **5%** in the table of t.
@ all
! z for a small sample with s.

## What it means
find: interpret a confidence interval, what does 95% confidence mean

+ "If many samples were taken and an interval made from each, about 95% of these intervals would contain the true mean."
! "The probability that μ is in this interval is 95%." μ is fixed: it is in it, or not.

## A claim
find: does the interval support the claim, compare two confidence intervals overlap

The claimed value is **inside**: the data gives no evidence against it. **Outside**: there is evidence that the mean is different.
It is the same as a two-tailed test: 95% goes with 5%.
**Two samples, two intervals:** they overlap: not enough evidence that the means differ. A's is wholly below B's: evidence that μ(B) > μ(A).

## Width
find: width of the confidence interval, sample size needed

Width = $(2z*σ)/√n$. Smaller with a larger n, larger with more confidence. Half the width: **4** times the sample.
σ = 6, 95%, width at most 2:
1. $(2×1.96×6)/√n≤2$
2. $√n≥11.76$
3. n ≥ 138.3, so **139**

## The large-sample case
find: central limit theorem

For a large sample the sample mean is about normal whatever the population is (central limit theorem). So no normal assumption is needed there.
@ aqa
Large: n is 30 or more.
@ all

## Go on
[Work one out](solve:Further: Confidence Interval)
@ aqa edexcel mei
[t test](note:SG1)
@ all
