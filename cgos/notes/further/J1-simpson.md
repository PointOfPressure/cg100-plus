ref: aqa J1, edexcel FP1 6.2
boards: aqa edexcel
option: edexcel FP1
group: Numerical Methods
find: numerical integration Simpson's rule mid-ordinate rule strips ordinates approximate area simpsons midordinate
find: use Simpson's rule with five ordinates, use the mid-ordinate rule with four strips

# Simpson, Mid-ordinate

@ aqa
$$h/3*(y_0+y_n+4*"odd"+2*"even")$$ given
**odd** = y₁ + y₃ + …, **even** = y₂ + y₄ + … (without the ends). $h=(b-a)/n$, and n must be **even**.
Mid-ordinate rule: **h × (sum of the heights at the middle of each strip)**, given.
@ edexcel
$$h/3*(y_0+y_n+4*"odd"+2*"even")$$ learn
**odd** = y₁ + y₃ + …, **even** = y₂ + y₄ + … (without the ends). $h=(b-a)/n$, and n must be **even**.
@ all

## Worked example
$$∫_0^1 e^(x^2)*dx$$
4 strips: h = 0.25
| x | y | × |
|---|---|---|
| 0 | 1 | 1 |
| 0.25 | 1.064494 | 4 |
| 0.5 | 1.284025 | 2 |
| 0.75 | 1.755055 | 4 |
| 1 | 2.718282 | 1 |

The last column times y, added up: 17.56453
$0.25/3×17.56453$ = **1.464** (4 s.f.)
+ Keep 6 decimals in the table, round once at the end.
! 4 strips have **5** ordinates. "5 ordinates" means n = 4.
@ aqa

## Mid-ordinate
find: mid-ordinate rule example

The same integral. The middles are 0.125, 0.375, 0.625, 0.875:
1. Add the heights there:
$$1.015748+1.150993+1.477904+2.150338$$
$$=5.794983$$
2. Times h: 0.25 × 5.794983 = **1.449**
```fig 110
view 40 6 300 100 -0.1 1.15 -0.1 3
axes
poly 0 0 0 1.0157 0.25 1.0157 0.25 0 blue fill:blue
poly 0.25 0 0.25 1.151 0.5 1.151 0.5 0 blue fill:blue
poly 0.5 0 0.5 1.4779 0.75 1.4779 0.75 0 blue fill:blue
poly 0.75 0 0.75 2.1503 1 2.1503 1 0 blue fill:blue
plot e^(x^2) 0 1.04 red thick
dot 0.125 1.0157 2
dot 0.375 1.151 2
dot 0.625 1.4779 2
dot 0.875 2.1503 2
```
+ The curve bends **up**: the mid-ordinate rule gives too little, as here (the integral is 1.4627). Bends **down**: too much.
@ all

## Better, and how good?
find: improve the approximation, more strips, percentage error

+ More strips (smaller h) give a better value.
+ Simpson is exact for cubics, and usually much closer than the other rules with the same h.
+ Percentage error = (estimate − exact) ÷ exact × 100.

## Go on
[Work one out](solve:Further: Simpson's Rule)
[Euler](note:J2)
