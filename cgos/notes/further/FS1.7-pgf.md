ref: edexcel FS1 7.1
boards: edexcel
group: FS1: Generating Functions
option: edexcel FS1
find: probability generating function pgf G(t) = E(t^X) G'(1) mean variance edexcel FS1 7.2 7.3 sum of independent random variables
find: find the probability generating function of X, use the pgf to find the variance, find the value of k

# Generating Functions

$$G(t)=E(t^X)=∑P(X=x)*t^x$$ given
The probability of X = k is the **coefficient of $t^k$**.
| From G | |
|---|---|
| G(1) | = **1**: finds k |
| $G'(1)$ | = **E(X)** |
| G(0) | = P(X = 0) |

$$Var(X)=G''(1)+G'(1)-(G'(1))^2$$

The lines for E(X) and Var(X) are given.

## The four
find: pgf of binomial poisson geometric negative binomial prove

| X | G(t) |
|---|---|
| B(n, p) | $(1-p+pt)^n$ |
| Po(λ) | $e^(λ(t-1))$ |
| Geo(p) | $(pt)/(1-(1-p)*t)$ |
| NB(r, p) | $((pt)/(1-(1-p)*t))^r$ |

All four are given, but a **proof** may be asked.
**Prove Poisson:**
$$G(t)=∑(e^(-λ)*λ^x)/x!*t^x$$
$$=e^(-λ)*∑(λt)^x/x!$$
The sum is the series of $e^(λt)$:
$$=e^(-λ)*e^(λt)=e^(λ(t-1))$$
**Prove geometric:**
$$G(t)=∑p*(1-p)^(x-1)*t^x$$
is a geometric series, first term pt, ratio (1 − p)t:
$$=(pt)/(1-(1-p)*t)$$

## Worked example
$G(t)=k(1+2t)^3$
1. G(1) = 27k = 1: **$k=1/27$**
2. P(X = 2) is the coefficient of t²: $(3×4)/27$ = **$4/9$**
3. $G'(t)=6/27*(1+2t)^2$, so E(X) = G'(1) = **2**
4. $G''(t)=24/27*(1+2t)$, so $G''(1)=8/3$
5. Var(X):
$$8/3+2-2^2$$
**$$=2/3$$**
! Var = $G''(1)$. It needs $+G'(1)-(G'(1))^2$.

## Sums
find: pgf of X + Y, aX + b

X, Y **independent**: the function of X + Y is the two **multiplied** (given).
aX + b: **$t^b*G(t^a)$**
Po(λ) and Po(μ):
$$e^(λ(t-1))*e^(μ(t-1))=e^((λ+μ)*(t-1))$$
the function of Po(λ + μ). Same function, same distribution.

## Go on
[Work one out](solve:Further: Generating Function)
[Geometric](note:FS1 3.1)
