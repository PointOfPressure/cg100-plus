ref: aqa E3, edexcel 5.3, ocr 4.08e, mei Pc3
group: Further Calculus
find: mean value of a function average value over an interval
find: find the mean value of f(x) over the interval, hence deduce the mean value of

# Mean Value

@ aqa edexcel
$$1/(b-a)*∫_a^b f(x)*dx$$ learn
@ ocr mei
$$1/(b-a)*∫_a^b f(x)*dx$$ given
@ all
It is the height of the rectangle on [a, b] with the **same area** as the region under the curve.
```fig 110
view 20 6 340 100 -0.4 3.6 -0.2 1.3
axes "x" "y"
plot sin(x) 0 3.14159 blue thick fill:blue
line 0 0.6366 3.14159 0.6366 red thick
line 3.14159 0 3.14159 0.6366 red dash
tick x 3.14159 "π"
tick y 0.6366 "2/π"
```
sin x from 0 to π:
$$1/π*∫_0^π sin(x)*dx=1/π*[-cos(x)]_0^π$$
**$$=1/π*(1+1)=2/π$$**

## Quick ones
find: mean value of f(x)+k, 3f(x), mean of 2 - f(x)

If the mean value of f(x) on [a, b] is m, then on the same interval:
| Function | Mean |
|---|---|
| f(x) + k | m + k |
| kf(x) | km |
| 4 − 3f(x) | 4 − 3m |

! Taking the average of f(a) and f(b). That is right for a straight line, not in general.
! Forgetting to divide by b − a.

## Go on
[Work one out](solve:Further: Integral, Mean, Volume)
[Volumes](note:E2)
