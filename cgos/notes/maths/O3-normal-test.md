ref: aqa O3, edexcel S5.3
group: aqa O: Hypothesis testing, edexcel S5 Hypothesis testing
find: normal hypothesis test mean sample mean distribution z test critical value known variance test for the mean x bar
find: test whether the mean has changed, the mean has reduced, has increased, has decreased, find the critical region for the sample mean, distribution of the sample mean

# Test for a Mean

If $X"~"N(μ,σ^2)$, the mean of a sample of n is **$N(μ,σ^2/n)$**.
$$z=(bar(x)-μ)/(σ/sqrt(n))$$ given
1. **H₀: μ = ...**, H₁: μ >, < or ≠. μ is the **population** mean.
2. Work out z, or the p-value from the distribution of the sample mean.
3. Compare. Reject or not. A sentence in the story.

```fig 112
view 14 6 226 82 -3.4 3.4 0 1.05
plot e^(-x*x/2) 1.6449 3.4 full:red red
plot e^(-x*x/2) -3.4 3.4 blue thick
line -3.4 0 3.4 0
line 1.6449 0 1.6449 0.5 red
view
text 171 92 "1.645" red c
text 120 92 "0" c
text 236 16 "one tail, 5%:"
text 236 32 "reject for z > 1.645" red
text 236 56 "two tails, 5%: z > 1.96"
text 236 72 "or z < −1.96"
```

| Level | One tail | Two tails |
|---|---|---|
| 10% | 1.282 | 1.645 |
| 5% | 1.645 | 1.960 |
| 1% | 2.326 | 2.576 |

## Worked example
find: mean mass of packets, sample of 25, sigma known, one tailed

> Packets: σ = 12 g, mean should be 500 g. 25 packets have the mean 504.5 g. Is the mean higher? 5%.
1. H₀: μ = 500, H₁: μ > 500
2. The mean, less μ, divided by its own standard deviation:
**$$z=(504.5-500)/(12/sqrt(25))=4.5/2.4=1.875$$**
3. 1.875 > 1.645: **reject H₀**
4. There is sufficient evidence to suggest that the mean mass is more than 500 g.
**With a p-value:** $P(bar(X)>504.5)=0.0304$, below 0.05. The same.
**"Has it changed?"** two tails: 1.875 < 1.96, **do not** reject.
! Divide σ by **$√n$**. A single packet has σ = 12, the mean of 25 has 2.4.

## Critical region for the mean
find: critical value of the sample mean, find the range of values of the sample mean

$$500+1.6449×2.4=503.9$$
Reject H₀ for a sample mean **over 503.9 g**.

## What is assumed
find: assumption, random sample, standard deviation unchanged

- The sample is **random**.
- The quantity is **normally distributed**.
- σ is the known one and **has not changed**.

## Go on
[Normal Hypothesis Test](solve:Normal Hypothesis Test)
[Normal distribution](note:N2)
[Words and conclusions](note:O1)
