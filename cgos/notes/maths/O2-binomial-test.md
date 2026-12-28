ref: aqa O2, edexcel S5.2
group: aqa O: Hypothesis testing, edexcel S5 Hypothesis testing
find: binomial hypothesis test proportion critical region actual significance level p-value test probability one tail two tail
find: test at the 5% level whether the proportion has increased, find the critical region, state the actual significance level, carry out a hypothesis test

# Binomial Hypothesis Test

1. **H₀: p = ...**, H₁: p >, < or ≠. Say what p is.
2. **If H₀ is true, X ~ B(n, p).**
3. Find the chance of a result **as extreme or more** in the direction of H₁.
4. **Compare** with the level (two tails: half of it).
5. Reject or not, and a sentence in the story.

```fig 112
view 20 8 236 90 -0.8 14.8 0 0.21
poly -0.4 0 0.4 0 0.4 0.0008 -0.4 0.0008 fill:blue blue
poly 0.6 0 1.4 0 1.4 0.0068 0.6 0.0068 fill:blue blue
poly 1.6 0 2.4 0 2.4 0.0278 1.6 0.0278 fill:blue blue
poly 2.6 0 3.4 0 3.4 0.0716 2.6 0.0716 fill:blue blue
poly 3.6 0 4.4 0 4.4 0.1304 3.6 0.1304 fill:blue blue
poly 4.6 0 5.4 0 5.4 0.1789 4.6 0.1789 fill:blue blue
poly 5.6 0 6.4 0 6.4 0.1916 5.6 0.1916 fill:blue blue
poly 6.6 0 7.4 0 7.4 0.1643 6.6 0.1643 fill:blue blue
poly 7.6 0 8.4 0 8.4 0.1144 7.6 0.1144 fill:blue blue
poly 8.6 0 9.4 0 9.4 0.0654 8.6 0.0654 fill:blue blue
poly 9.6 0 10.4 0 10.4 0.0308 9.6 0.0308 full:red red
poly 10.6 0 11.4 0 11.4 0.0120 10.6 0.0120 full:red red
poly 11.6 0 12.4 0 12.4 0.0039 11.6 0.0039 full:red red
poly 12.6 0 13.4 0 13.4 0.0010 12.6 0.0010 full:red red
poly 13.6 0 14.4 0 14.4 0.0002 13.6 0.0002 full:red red
axes "" ""
tick x 0 "0"
tick x 5 "5"
tick x 10 "10"
view
text 246 20 "B(20, 0.3)" bold
text 246 42 "P(X ≥ 10)" red
text 246 58 "= 0.048" red
text 246 80 "less than 5%"
```

## Worked example
find: has the proportion increased, 10 out of 20, one tailed test

> 30% liked the old recipe. Of 20 people, 10 like the new one. Has it increased? 5% level.
1. p is the proportion that like it. H₀: $p=0.3$, H₁: $p>0.3$
2. X ~ B(20, 0.3)
3. **$P(X≥10)=1-P(X≤9)=0.0480$**
4. 0.0480 < 0.05: **reject H₀**
5. There is sufficient evidence to suggest that more than 30% like the new recipe.
! Not $P(X=10)$. It is "10 **or more**".
! $P(X≥10)$ is $1-P(X≤9)$: 9, not 10.

## Critical region
find: find the critical region, critical value, actual level of significance, probability of incorrectly rejecting

> The same test: which X reject H₀?
1. $P(X≥9)=0.1133$, too big
2. $P(X≥10)=0.0480$, the first below 0.05
3. **Critical region X ≥ 10.** 10 is the critical value.
4. **Actual level:** 0.0480, 4.8%. That is the chance to reject H₀ though it is true.
+ Show **both** probabilities, just under and just over the level.
! $P(X≥10)$ is not a region. Write **X ≥ 10**.

## Two tails
find: has changed, two-tailed binomial, 2.5% each tail

> H₁: p ≠ 0.3, 5%: at most 0.025 at each end
- $P(X≤1)=0.0076$, $P(X≤2)=0.0355$: lower part **X ≤ 1**
- $P(X≥11)=0.0171$, $P(X≥10)=0.0480$: upper part **X ≥ 11**
- Actual level: $0.0076+0.0171=0.0248$ (with all the digits)
**For one result:** is it above or below $n*p=6$? Test that tail against 0.025.

## Go on
[Binomial Hypothesis Test](solve:Binomial Hypothesis Test)
[Binomial distribution](note:N1)
[Words and conclusions](note:O1)
