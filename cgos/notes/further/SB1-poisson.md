ref: aqa SB1, edexcel FS1 2.1, ocr 5.02i, mei SR11
group: Statistics: Poisson Distribution, edexcel FS1: Poisson, Binomial
option: Statistics, edexcel FS1
find: mei SR12 SR13 SR14 SR15
find: ocr 5.02l, ocr 5.02m, ocr 5.02n
find: poisson distribution Po(lambda) mean equals variance conditions independent random constant rate sum of independent poisson aqa SB2 SB3 SB4 ocr 5.02j 5.02k poison
find: state two conditions for a Poisson distribution to be a suitable model, find the probability that at least

# Poisson Distribution

X ~ Po(λ) counts how often something happens in a fixed time or space, λ on average.
$$P(X=x)=(e^(-λ)*λ^x)/x!$$ given
**Mean = λ, variance = λ**, so $"SD"=√λ$.

## Conditions
find: conditions for poisson model, assumptions in context

The events happen
+ **independently** of each other
+ **singly**: not two at the same moment
+ at a **constant average rate**
+ at **random**
Name the thing: "calls arrive independently of each other", not "events are independent".
! "Constant rate". It is the **average** rate that is constant.
**From data:** mean and variance about equal supports a Poisson model. Say both numbers.

## Probabilities
find: at least, more than, fewer than, poisson cumulative

X ~ Po(2.5)
| Want | Do | |
|---|---|---|
| P(X = 3) | formula | 0.214 |
| P(X ≤ 1) | $e^(-2.5)*(1+2.5)$ | 0.287 |
| P(X ≥ 4) | 1 − P(X ≤ 3) | 0.242 |
| P(2 ≤ X ≤ 5) | P(X ≤ 5) − P(X ≤ 1) | 0.671 |

- "At least 4" is 1 − P(X ≤ **3**).

## Change the time
3 an hour is 4.5 in 90 minutes: **scale λ first**.

## Add two
find: sum of independent poisson variables

X ~ Po(λ) and Y ~ Po(μ), **independent**: X + Y ~ Po(λ + μ).
- It doesn't work for X − Y or for 2X: only sums of independent ones.

## Several days
find: probability that on exactly 3 of 5 days, poisson then binomial

First p from the Poisson for one day, then a binomial with n days.
@ edexcel

## Instead of a binomial
find: poisson approximation to the binomial

B(n, p) with n large and p small is about **Po(np)**.
@ all

## Go on
[Work one out](solve:Further: Poisson Distribution)
@ aqa edexcel
[Test a mean](note:SB5)
@ all
@ aqa ocr
[Time between events](note:SF1)
@ all
