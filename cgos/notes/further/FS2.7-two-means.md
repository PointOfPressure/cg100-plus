ref: edexcel FS2 5.4, mei SI11
boards: edexcel mei
group: edexcel FS2: Estimates, Tests, mei Statistics: Means and Tests
option: edexcel FS2, mei Statistics
find: mei SI10
find: difference between two means two sample t-test paired t-test pooled estimate of variance independent samples matched pairs edexcel FS2 5.5 7.2 7.3 mei SI10
find: test whether there is a difference between the means, assume equal variances, before and after, paired data

# Two Means

| Samples | Variances | Use |
|---|---|---|
| **pairs** (before and after) | – | one-sample t on the differences |
| independent, normal | known | z |
| independent, large | unknown | z with s² |
| independent, normal, small | unknown, **equal** | t, pooled s² |

+ First question: does each value of one list belong to one of the other? Then it is **paired**.

## Paired
find: paired t-test differences

Differences 3, 1, 4, −1, 2, 3 (after − before):
1. H₀: mean difference = 0, H₁: mean difference > 0
2. Mean 2, s² = 3.2, n = 6
3. The test value:
$$t=2/√(3.2/6)$$
**$$=2.74$$**
4. ν = 5, 5% one tail: 2.015. Reject H₀.
Condition: the **differences** are normal.
Why pairs: the differences between the people drop out.
@ edexcel

## z
find: difference of means known variances large samples

$$z=(bar(x)-bar(y)-(μ_x-μ_y))/sqrt(σ_x^2/n_x+σ_y^2/n_y)$$ given
Variances **add**. H₀ usually: the difference of the means = 0; "at least 5 more" gives 5.
Unknown variances, large samples: s² for σ². The central limit theorem makes both means nearly normal, s² is close to σ².

## Pooled t
find: pooled estimate of variance two sample t test

The two samples together give one estimate **s²** of the variance:
$$((n_1-1)s_1^2+(n_2-1)s_2^2)/(n_1+n_2-2)$$ given
$$t=(bar(x)-bar(y))/(s*sqrt(1/n_1+1/n_2))$$ given
ν = n₁ + n₂ − 2. Conditions: normal, independent, **equal variances** (test it with F).
**Example:** n 8 and 10, means 24.5 and 22.1, s² 4.2 and 5.1
1. Pooled variance:
$$s^2=(7×4.2+9×5.1)/16=4.706$$
2. $1/8+1/10=0.225$, so
$$t=(24.5-22.1)/√(4.706×0.225)$$
**$$=2.33$$**
3. ν = 16, 5% two tails: 2.120. Reject H₀: the means differ.
4. 95% interval: 2.4 ± 2.120 × 1.029: **0.22 to 4.58**
0 isn't in it: the same answer.
! Averaging the two s² when n₁ ≠ n₂.
@ all

## Go on
[Work one out](solve:Further: Difference of Two Means)
[One mean, t](note:SG1)
@ edexcel
[Equal variances?](note:FS2 6.1)
@ all
