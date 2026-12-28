ref: aqa DF5, edexcel D2 5.3, ocr 7.08e
boards: aqa edexcel ocr
group: Discrete: Game Theory, edexcel D2: Game Theory
option: Discrete, edexcel D2
find: mixed strategy optimal mixed strategy expected pay-off probability graphical method 2 by n game value of the game no stable solution
find: find the optimal mixed strategy, find the value of the game, expected winnings

# Mixed Strategies

No stable solution: choose at random with fixed probabilities. Best when the **worst** expected pay-off is as large as possible.

| | B₁ | B₂ | B₃ |
|---|---|---|---|
| A₁ (p) | 3 | −1 | 2 |
| A₂ (1 − p) | −2 | 4 | 1 |

```fig 130
slider P 0.3 0 1 0.1 "p ="
view 40 6 214 124 0 1.1 -3 5
axes "p" ""
tick x 1 "1"
tick y 4 "4"
tick y -2 "-2"
plot 5*x-2 0 1 blue thick
plot 4-5*x 0 1 red thick
plot x+1 0 1 green thick
line P -3 P 5 dash
dot P (5*P-2+4-5*P-abs(10*P-6))/2 4
view
text 224 22 "B₁: 5p − 2" blue
text 224 40 "B₂: 4 − 5p" red
text 224 58 "B₃: p + 1" green
num 224 84 "worst case " (2-abs(10*P-6))/2 2
text 224 104 "largest at p = 0.6"
```

## Method
1. A plays A₁ with probability p, A₂ with 1 − p.
2. Expected pay-off against each column:
- B₁: $3p-2(1-p)=5p-2$
- B₂: $-p+4(1-p)=4-5p$
- B₃: $2p+(1-p)=p+1$

3. Draw the lines for 0 ≤ p ≤ 1. The **lower edge** of them all is what A is sure of. Its **highest point** is best.
4. There $5p-2=4-5p$, so p = 0.6. Value: $5×0.6-2=1$
5. "A plays A₁ with probability 0.6 and A₂ with 0.4. The value of the game is 1."
! Taking any crossing. It must be on the lower edge: at p = 0.6, B₃ gives 1.6, above.
! Not saying the probability of **both** strategies.
The best point can also be at p = 0 or p = 1.

## The other player
find: optimal mixed strategy for the column player

B₃ is above the best point, so B never plays it. B₁ with q, B₂ with 1 − q; both rows give the value:
$3q-(1-q)=1$, so q = **0.5**. Check: $-2q+4(1-q)=1$
For an **n × 2** game: B's lines, the **upper** edge, its **lowest** point. Or change all signs, swap rows and columns, and do it as above for B; then change the sign of the value back.

## 2 × 2 at once
For rows a, b and c, d without a stable solution:
$$p=(d-c)/(a+d-b-c)$$ learn

$$V=(a*d-b*c)/(a+d-b-c)$$ learn

## What it means
find: explain what the value of the game means

The value is the **average** over many games, not what you get in one. Against another way of playing A still averages at least 1.

## Go on
[Work out a game](form:Zero-Sum Game)
[Bigger games](note:DF6)
[Dominance first](note:DF1#Dominance)
