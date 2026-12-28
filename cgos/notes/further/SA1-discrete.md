ref: aqa SA1, edexcel FS1 1.1, ocr 5.02a, mei SR1
group: Statistics: Discrete Variables, edexcel FS1: Discrete Variables
option: Statistics, edexcel FS1
find: mei SR2 SR3 SR4 SR5
find: discrete random variable expectation expected value variance standard deviation median mode E(X) Var(X) E(aX+b) E(g(X)) probability distribution table aqa SA2 SA3 SA4 SA5 ocr 5.02b 5.02c
find: find E(X) and Var(X), find the value of k, find E(5X^3)

# Discrete Variables

> $E(X)=∑x*p$
> $E(X^2)=∑x^2*p$
> $Var(X)=E(X^2)-(E(X))^2$
The mean μ is E(X), the standard deviation $√(Var(X))$. All probabilities add up to **1**.
@ aqa
Learn these.
@ edexcel ocr mei
E(X) and Var(X) are given.
@ all

## Worked example
| x | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| P(X = x) | 0.1 | 0.3 | 0.4 | 0.2 |

1. E(X) = 0 + 0.3 + 0.8 + 0.6 = **1.7**
2. E(X²) = 0 + 0.3 + 1.6 + 1.8 = 3.7
3. $Var(X)=3.7-1.7^2$ = **0.81**, SD = 0.9
4. **Mode** 2 (most likely). **Median** 2: the first x where the running total reaches 0.5 (0.1, 0.4, **0.8**). If the total is **exactly** 0.5 at some x, take the middle between that x and the next.
! Forgetting to take away the mean **squared**.

## Given as a function
find: P(X=x) = kx, find k

P(X = x) = kx for x = 1, 2, 3, 4:
k(1 + 2 + 3 + 4) = 1, so 10k = 1 and $k=1/10$.
+ Write the table first. Then everything is as above.

## Linear functions
find: E(aX+b), Var(aX+b)

> E(aX + b) = aE(X) + b
> $Var(aX+b)=a^2*Var(X)$
Above:
- E(3X − 2) = 3 × 1.7 − 2 = 3.1
- Var(3X − 2) = 9 × 0.81 = 7.29
- Var: + b does nothing, and a is **squared**: Var(−X) = Var(X).

## Any function
find: E(g(X)), E(5X^3), Var(6/X)

**E(g(X)) = Σg(x)p**: add g(x) in the table and use the same p.
- E(5X²) = 5 × 3.7 = 18.5
- For $6/X$:
$$Var(6/X)=36*(E(1/X^2)-(E(1/X))^2)$$
- $E(1/X)$ is **not** $1/E(X)$, and E(X²) is not (E(X))².

## Go on
[Work one out](solve:Further: Discrete X: E, Var)
@ aqa ocr mei
[Uniform](note:SA6)
@ all
[Sum of two](note:SD8)
