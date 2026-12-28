ref: aqa I3, edexcel 9.3, ocr 4.10b, mei Pp20
group: Differential Equations
find: modelling with differential equations tank salt mixing rate in minus rate out air resistance terminal velocity proportional to form a differential equation mei Pp19 Pp21 Pp22
find: show that the amount of salt satisfies the differential equation, explain how the model could be refined

# Modelling with DEs

**Rate of change = rate in − rate out.** For motion: **force = mass × acceleration**, with acceleration $dv/dt$ or $v*dv/dx$.

## Words to an equation
find: rate of change is proportional to, form a differential equation from words

| Words | Equation |
|---|---|
| grows in proportion to its size | $dP/dt=kP$ |
| cools in proportion to the difference | $dT/dt=-k(T-T_0)$ |
| resistance proportional to speed | $m*dv/dt=mg-kv$ |
| resistance proportional to speed squared | $m*dv/dt=mg-kv^2$ |

+ Say what each letter stands for and its unit. + or − follows from what grows.

## A tank
find: tank contains litres of water, salt solution flows in, brine

100 litres of pure water. 3 litres a minute flow in with 5 g of salt a litre; 2 litres a minute of the mixture flow out. Find the salt, s g, after t minutes.
1. In: 3 × 5 = 15 g a minute
2. Volume: 100 + (3 − 2)t = 100 + t
3. Out: $2×s/(100+t)$
4. In − out:
**$$ds/dt=15-(2s)/(100+t)$$**
5. Integrating factor $(100+t)^2$:
$$d/dt*(s(100+t)^2)=15(100+t)^2$$
$$s(100+t)^2=5(100+t)^3+c$$
6. s = 0 at t = 0: $c=-5×100^3$ = −5 000 000
! Volume 100 when more flows in than out. It changes.

## Falling with resistance
find: terminal velocity, limiting speed

$dv/dt=g-kv$, v = 0 at t = 0:
$$v=g/k*(1-e^(-kt))$$
**Terminal speed:** let t → ∞, or put $dv/dt=0$: $v=g/k$.
With x instead of t: $v*dv/dx=g-kv$.

## Criticise the model
find: limitation of the model, assumption, refine

+ Assumptions: mixed evenly and at once; constant rates; no other forces.
+ Long term: does it grow without limit? Is that possible?
+ Refine: name **one** thing and say how it changes the equation.

## Go on
[Work one out](solve:Further: Differential Equation)
[Integrating factor](note:I1)
[Two linked quantities](note:I9)
