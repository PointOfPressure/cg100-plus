ref: R16
group: R: Ratio and proportion
find: compound interest growth and decay depreciation exponential growth repeated percentage change savings population half life per annum
find: work out the value of the car after 3 years, how many years until, work out the interest rate, invests £2000 for 3 years at 2.5% compound interest

# Growth and Decay

$$P*(1+r/100)^n$$ given
**$"start"×"multiplier"^n$**. Growth: above 1. Decay: below 1.
> £2000 at 2.5% compound interest for 3 years: $2000×1.025^3$ = **£2153.78**
Interest only: £153.78.
> A car, £12 000, loses 18% a year. After 4 years: $12000×0.82^4$ = **£5425.46**

## See the difference
find: simple or compound interest graph

```fig 118
slider R 10 1 20 1 "Rate per year / %"
view 40 8 300 108 0 12 80 640
axes "years" "£"
tick x 5 "5"
tick x 10 "10"
tick y 100 "100"
tick y 300 "300"
tick y 500 "500"
plot 100*(1+R*x/100) 0 10 grey dash thick
plot 100*(1+R/100)^x 0 10 blue thick
```
Compound: blue. Simple: dashed. Both start with £100.

## Find the rate
find: work out the value of r, percentage rate

> £5000 becomes £5618 in 2 years.
1. $m^2=5618/5000=1.1236$
2. $m=sqrt(1.1236)=1.06$
3. **6%**
For 3 years: cube root.
! Dividing the total change by the number of years.

## Find the years
find: how many complete years, after how many years will it be worth less than half

Try values of n, and write them down.
> $500×1.04^n>600$: n = 4 gives 584.93, n = 5 gives 608.33. **5 years**.
+ Show the value just before and just after.

## Different rates
> 3% the first year, then 1.5% for 2 years: $P×1.03×1.015^2$

## Year after year with a change
find: iterative growth, adds 50 each year

$P_(n+1)=1.03(P_n+50)$: put in 50, then add 3%. Work out one year at a time.

## Go on
[Repeated % Change](form:Repeated % Change)
[Percentages](note:R9)
[Iteration](note:A20)
