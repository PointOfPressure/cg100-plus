ref: aqa N2, edexcel S4.2
group: aqa N: Statistical distributions, edexcel S4 Statistical distributions
find: normal distribution bell curve mean standard deviation z score inverse normal standardise points of inflection find mu and sigma unknown mean gaussian
find: X ~ N(mu, sigma^2), find the probability that, find the value of k such that P(X>k) =, find the mean and the standard deviation

# Normal Distribution

**$X"~"N(μ,σ^2)$**: the second number is the **variance**. $N(50,16)$ has σ = 4.
```fig 128
slider A -1 -3 3 0.25 "from, in σ"
slider B 1 -3 3 0.25 "to, in σ"
view 14 6 226 72 -3.4 3.4 0 1.05
plot e^(-x*x/2) A B fill:blue
plot e^(-x*x/2) -3.4 3.4 blue thick
line -3.4 0 3.4 0
dot -1 0.6065 3 red
dot 1 0.6065 3 red
view
text 120 80 "μ" c
text 89 80 "μ−σ" c size:1
text 154 80 "μ+σ" c size:1
text 236 14 "within σ: 68%"
text 236 32 "within 2σ: 95%"
text 236 50 "within 3σ: 99.7%"
text 236 70 "red: inflections" red
```
- Symmetrical about μ, **mean = median = mode**, total area 1.
- **Points of inflection** at $μ-σ$ and $μ+σ$.
- The chance of one exact value is 0, so < and ≤ are the same.

## Find a probability
find: normal cd, lower upper, calculator, P(X<55), between

> $X"~"N(50,4^2)$
- **$P(X<55)=0.894$**
- **$P(45<X<55)=0.789$**
- **$P(X>55)=1-0.894=0.106$**
Calculator: Distribution, Normal CD. No lower end: a very small number, such as $-10^99$.
+ Draw the curve, shade, and see if your answer fits: over or under 0.5?

## Find the value
find: inverse normal, given probability find k, top 10 percent, percentile

> $P(X>k)=0.1$ for $N(50,4^2)$. Find k.
1. The calculator's Inverse Normal wants the area to the **left**: 0.9
2. **k = 55.1**
**Quartiles:** inverse normal with 0.25 and 0.75: $μ±0.674σ$. So the **IQR is 1.35σ**, here 5.40.

## z
find: standard normal, standardise, z = (x - mu)/sigma, Z ~ N(0,1)

$$z=(x-μ)/σ$$ learn
How many standard deviations above the mean. $Z"~"N(0,1)$.

## Find μ or σ
find: unknown mean, unknown standard deviation, simultaneous equations, two probabilities

> $P(X<20)=0.1$ and $P(X>35)=0.2$
1. z with 0.1 to its left: −1.2816
2. z with 0.8 to its left: 0.8416
3. x = μ + zσ, twice:
$$20=μ-1.2816σ$$
$$35=μ+0.8416σ$$
4. Take away: $15=2.1232σ$, so **$σ=7.06$**
5. Put it in: **$μ=20+1.2816×7.065=29.1$**
! A value below the mean has a **negative** z.
! "0.2 above" is 0.8 to the left.

## Is it normal?
find: is a normal model suitable, histogram bell shape, explain why not normal

- Yes: continuous, one peak, symmetrical, nearly everything within 3σ of the mean.
- No: skewed, two peaks, or $μ-2σ$ or $μ-3σ$ would be **impossible**, such as a negative time.
- From data: use the sample's mean and standard deviation for μ and σ.
@ edexcel
## Instead of the binomial
find: normal approximation to the binomial, continuity correction, n large p close to 0.5

$X"~"B(n,p)$, **n large and p near 0.5:** use a normal Y with a **continuity correction**.
$$Y"~"N(n*p,n*p*(1-p))$$
| Binomial | Normal |
|---|---|
| $P(X≤50)$ | $P(Y<50.5)$ |
| $P(X<50)$ | $P(Y<49.5)$ |
| $P(X≥50)$ | $P(Y>49.5)$ |
| $P(X=50)$ | $P(49.5<Y<50.5)$ |
**B(100, 0.45):** the mean is $100×0.45=45$, the variance $45×0.55=24.75$.
**$$P(X≤50)≈P(Y<50.5)=0.866$$**
! The second number is the variance, 24.75. $σ=√24.75=4.97$.
@ all
## Go on
[Normal Distribution](solve:Normal Distribution)
[Normal hypothesis test](note:O3)
[Binomial distribution](note:N1)
