ref: aqa I9, edexcel 9.9, ocr 4.10h, mei Pc18
group: Differential Equations
find: coupled first order differential equations simultaneous linear system predator prey two dependent variables eliminate y
find: show that d2x/dt2 , find x and y in terms of t, rabbits and foxes population model

# Coupled Equations

Two linked quantities x and y, both changing with t. **Get y alone from the first equation, differentiate, put both into the second:** a second-order equation in x only.

## Worked example
$$dx/dt=x+2y$$
$$dy/dt=2x+y$$
x = 4 and y = 2 at t = 0. Below, $x'$ means $dx/dt$.
1. From the first: $y=1/2*(x'-x)$
2. Differentiate: $y'=1/2*(x''-x')$
3. Into the second:
$$1/2*(x''-x')=2x+1/2*(x'-x)$$
4. × 2 and tidy: **$x''-2x'-3x=0$**
5. $λ^2-2λ-3=0$: λ = 3, −1
$$x=A*e^(3t)+B*e^(-t)$$
6. $x'=3A*e^(3t)-B*e^(-t)$, into step 1:
$$y=A*e^(3t)-B*e^(-t)$$
7. t = 0: A + B = 4 and A − B = 2, so A = 3, B = 1
**$$x=3e^(3t)+e^(-t)$$**
**$$y=3e^(3t)-e^(-t)$$**
! New constants for y. It uses the **same** A and B: get y from step 1, not from a new second-order equation.
+ $x'$ at t = 0 comes from the first equation: 4 + 2 × 2 = 8.

- With f(t) or g(t) on the right as well, the steps are the same. The second-order equation gets a right side: find a particular integral, as in the note at the end.

## A shorter way for the equation
$x'=ax+by$ and $y'=cx+dy$ always give
**$$x''-(a+d)*x'+(ad-bc)*x=0$$**
Use it to check; show the steps.

## What the numbers mean
find: interpret the terms in the predator-prey model

| $dx/dt=0.3x-0.1y$ | Means |
|---|---|
| +0.3x | x would grow alone, at a rate in proportion to x |
| −0.1y | y makes x fall, such as foxes eating rabbits |

+ Criticise: a negative number of animals is impossible, so the model stops when x = 0. Growth without end is not realistic.
+ Complex roots: the populations rise and fall in turns.

## Go on
[Work one out](solve:Further: dx/dt and dy/dt)
[Second order equations](note:I2)
[Particular integrals](note:I5)
