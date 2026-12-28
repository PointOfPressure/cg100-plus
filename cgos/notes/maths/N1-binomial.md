ref: aqa N1, edexcel S4.1
group: aqa N: Statistical distributions, edexcel S4 Statistical distributions
find: binomial distribution discrete random variable probability distribution table uniform distribution conditions for binomial cumulative at least at most mean variance np expected value expected number binomal
find: X ~ B(n,p), find P(X >= 8), state two assumptions, find the value of k, more than, fewer than, probability that at least

# Binomial Distribution

**X ~ B(n, p):** the number of successes in n trials.
**It fits when:** a **fixed number** n of trials; each is **success or failure**; the **same p** each time; trials are **independent**.
$$P(X=x)=col(n,x)*p^x*(1-p)^(n-x)$$ given
Mean $n*p$, variance **$n*p*(1-p)$** (given).

```fig 132
slider P 0.3 0.05 0.95 0.05 "p"
view 20 8 230 96 -0.7 10.9 0 0.45
poly -0.35 0 0.35 0 0.35 1*P^0*(1-P)^10 -0.35 1*P^0*(1-P)^10 fill:blue blue
poly 0.65 0 1.35 0 1.35 10*P^1*(1-P)^9 0.65 10*P^1*(1-P)^9 fill:blue blue
poly 1.65 0 2.35 0 2.35 45*P^2*(1-P)^8 1.65 45*P^2*(1-P)^8 fill:blue blue
poly 2.65 0 3.35 0 3.35 120*P^3*(1-P)^7 2.65 120*P^3*(1-P)^7 fill:blue blue
poly 3.65 0 4.35 0 4.35 210*P^4*(1-P)^6 3.65 210*P^4*(1-P)^6 fill:blue blue
poly 4.65 0 5.35 0 5.35 252*P^5*(1-P)^5 4.65 252*P^5*(1-P)^5 fill:blue blue
poly 5.65 0 6.35 0 6.35 210*P^6*(1-P)^4 5.65 210*P^6*(1-P)^4 fill:blue blue
poly 6.65 0 7.35 0 7.35 120*P^7*(1-P)^3 6.65 120*P^7*(1-P)^3 fill:blue blue
poly 7.65 0 8.35 0 8.35 45*P^8*(1-P)^2 7.65 45*P^8*(1-P)^2 fill:blue blue
poly 8.65 0 9.35 0 9.35 10*P^9*(1-P)^1 8.65 10*P^9*(1-P)^1 fill:blue blue
poly 9.65 0 10.35 0 10.35 1*P^10*(1-P)^0 9.65 1*P^10*(1-P)^0 fill:blue blue
axes "" ""
tick x 0 "0"
tick x 5 "5"
tick x 10 "10"
view
text 244 24 "B(10, p)" bold
num 244 46 "mean: " 10*P 2
num 244 66 "variance: " 10*P*(1-P) 3
```

## From words to ≤
find: at least, more than, fewer than, no more than, between, calculator cumulative

The calculator's cumulative gives **$P(X≤x)$**. Turn every question into that.
| Words | Means | Type |
|---|---|---|
| at most 5 | X ≤ 5 | $P(X≤5)$ |
| fewer than 5 | X ≤ 4 | $P(X≤4)$ |
| at least 5 | X ≥ 5 | $1-P(X≤4)$ |
| more than 5 | X ≥ 6 | $1-P(X≤5)$ |
| 4 < X < 9 | 5 to 8 | $P(X≤8)-P(X≤4)$ |

## Worked example
find: X ~ B(20, 0.3), calculate probabilities

> X ~ B(20, 0.3)
- **$P(X=5)=0.179$**
- **$P(X≤5)=0.416$**
- $P(X≥8)=1-P(X≤7)$
**$$1-0.7723=0.228$$**
- Mean: $20×0.3=6$
- Variance: $6×0.7=4.2$, standard deviation $√4.2=2.05$
+ Write the distribution, "X ~ B(20, 0.3)", and the P you work out.

## Two harder kinds
find: find the smallest n, at least one, probability greater than 0.95, binomial inside a binomial

> Least n with $P("at least one")>0.95$, p = 0.1
1. None at all: $0.9^n$, so $1-0.9^n>0.95$
2. $0.9^n<0.05$
3. Take ln. ln 0.9 is negative, so < turns to >:
$$n>ln(0.05)/ln(0.9)=28.4$$
4. **n = 29**
**"In 3 of the next 5 weeks":** the answer for one week is the new p: Y ~ B(5, that p).

## Any table of chances
find: probability distribution, find k, sum of probabilities is 1, uniform discrete, X takes values

| x | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| $P(X=x)$ | k | 2k | 3k | 4k |
**All add up to 1:** $10k=1$, so **$k=0.1$**. $P(X≥3)=3k+4k=0.7$.
**Uniform:** all equally likely, such as a fair die: $1/6$ each.

## Is it binomial?
find: explain why binomial is suitable, comment on the assumptions

Say the conditions **in the story**: "each seed germinates with the same chance, independently of the others."
+ Asked for **assumptions**: give these two, the same chance and independent trials. A fixed number that the question tells you is none.
! It is the **trials** that are independent, not "the probability".
**Does data fit B(n, p)?** Compare the data's mean with **$n*p$** and its variance with $n*p*(1-p)$. Both near: it supports the model.
Not binomial: taking **without replacement** from a small group (p changes), or no fixed n ("until the first six").

## Go on
[Binomial Distribution](solve:Binomial Distribution)
[Binomial hypothesis test](note:O2)
[Normal distribution](note:N2)
