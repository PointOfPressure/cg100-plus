ref: edexcel FS1 5.1, ocr 5.05a, mei SI6
boards: edexcel ocr mei
group: Statistics: Means and Tests, edexcel FS1: Central Limit Theorem
option: edexcel FS1, ocr Statistics, mei Statistics
find: mei SI3 SI4 SI5 SR30
find: central limit theorem distribution of the sample mean standard error approximately normal large sample ocr 5.05c mei SI3 SI4 SI5 clt
find: use the central limit theorem to estimate the probability that the mean of the sample, why was the central limit theorem necessary

# Central Limit Theorem

Take a random sample of n from **any** population with mean μ and variance σ². For **large n** the sample mean is approximately normal:
$$bar(X)≈N(μ,σ^2/n)$$
The standard deviation $σ/√n$ is the **standard error**.
@ ocr

Large: about n > 25.
@ mei

Large: about n > 30.
@ all

## When do you need it?
| Population | Sample mean |
|---|---|
| normal | normal **exactly**, any n. No theorem needed |
| not normal, or unknown | approximately normal, only if n is large |

+ "The population isn't known to be normal, but n = 50 is large, so by the central limit theorem …"
- It says nothing about X itself. X doesn't become normal.

## Worked example
find: sample of 50 from a Poisson distribution, mean of a sample greater than

X ~ Po(3), sample of 50. P(mean > 3.4)?
1. μ = 3, σ² = 3, so variance of the mean $3/50=0.06$
2. Standardise:
$$z=(3.4-3)/√0.06=1.633$$
3. P(Z > 1.633) = **0.0512**
Total instead of mean: ΣX ≈ N(nμ, nσ²).
! Dividing by n twice, or forgetting it: use $√(σ^2/n)$.

@ mei
## Continuity correction
find: continuity correction discrete total

A total of whole numbers: go to the half. X ~ Po(3), 50 of them: total ≈ N(150, 150).
1. P(total > 170) = P(total ≥ 171) ≈ P(Y > **170.5**)
2. $z=20.5/√150=1.674$
3. **0.0471**
@ all

## How large must n be?
P(mean within 0.2 of μ) ≥ 0.95:
1. $0.2≥(1.96σ)/√n$
2. $√n≥(1.96σ)/0.2$
3. $n≥((1.96σ)/0.2)^2$. Round **up**.
@ ocr mei

## Test a mean
find: hypothesis test population mean normal z test large sample unknown variance

H₀: μ = 20, H₁: μ > 20, n = 40, mean 20.9, s² = 6.4
1. The test value:
$$z=(20.9-20)/√(6.4/40)=2.25$$
2. 5%, one tail: 1.645. 2.25 > 1.645: reject H₀.
3. "There is evidence that the mean … has gone up."
Large n: s² may stand for σ². Small n, normal population, σ² unknown: t.
@ all

## Go on
[Normal in Calculate](search:Normal CD)
[Confidence intervals](note:SI7)
[Estimates](note:FS2 5.1)
