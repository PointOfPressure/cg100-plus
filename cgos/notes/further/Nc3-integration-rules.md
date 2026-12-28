ref: mei Nc3
boards: mei
group: Numerical Methods
option: mei Numerical Methods
find: numerical integration midpoint rule trapezium rule Simpson's rule relationship Tn Mn S2n simpsons mei Nc4
find: find T2n, M2n and S4n, state the value of the integral as accurately as possible, is it an overestimate or an underestimate

# Midpoint, Trapezium, Simpson

> Mₙ = h × (sum of the heights in the **middle** of each strip)
> Tₙ = $1/2*h$ × (ends + 2 × the others)
> S₂ₙ = $1/3*h$ × (ends + 4 × odd + 2 × even), here $h=(b-a)/(2n)$
All given, and so are the short cuts:
$$T_(2n)=1/2*(M_n+T_n)$$ given
$$S_(2n)=1/3*(2M_n+T_n)=1/3*(4T_(2n)-T_n)$$ given

## Fill in a table
$$∫_0^1 e^(-x^2)*dx$$
| n | Mₙ | Tₙ | S₂ₙ |
|---|---|---|---|
| 1 | 0.778 801 | 0.683 940 | 0.747 180 |
| 2 | 0.754 598 | 0.731 370 | 0.746 855 |
| 4 | 0.748 747 | 0.742 984 | 0.746 826 |
| 8 | 0.747 304 | 0.745 866 | 0.746 824 |

$$T_2=1/2*(0.778801+0.683940)$$
**$$=0.731370$$**
$$S_2=1/3*(2×0.778801+0.683940)$$
**$$=0.747180$$**
Answer: **0.7468**, or 0.746 82: the last two Simpson values agree.
+ Only M needs new values of f. T and S come from the row before.

## Too large or too small?
find: concave convex overestimate underestimate

| The curve | Trapezium | Midpoint |
|---|---|---|
| bends up (f″ > 0) | too **large** | too **small** |
| bends down (f″ < 0) | too small | too large |

So the integral lies **between** Mₙ and Tₙ if the bend doesn't change.
```fig 96
view 16 4 170 90 0.2 2.2 0 2.6
axes "x" "y"
plot 0.3+x^2/2 0.3 2.1 blue thick
line 0.5 0 0.5 0.425 1.9 2.105 1.9 0 red
view 196 4 356 90 0.2 2.2 0 2.6
axes "x" "y"
plot 0.3+x^2/2 0.3 2.1 blue thick
line 0.5 0 0.5 1.02 1.9 1.02 1.9 0 green
text 0.85 1.9 "midpoint" green c
view
text 70 20 "trapezium" red c
```

## Order
Midpoint and trapezium: second order: twice the strips, error ÷ 4. Simpson: fourth order: error ÷ 16.
Not if a derivative is infinite somewhere, such as $√x$ at 0: check with the ratio of differences.

## Go on
[Work one out](solve:Further: Midpoint, Trapezium)
[Better by extrapolation](note:NU7)
