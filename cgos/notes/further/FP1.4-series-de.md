ref: edexcel FP1 3.1
boards: edexcel
group: FP1: Differential Equations, Numerical
option: edexcel FP1
find: series solution of a differential equation Taylor series method repeated differentiation powers of x initial conditions
find: find a series solution for y in ascending powers of x up to and including the term in x^4

# Series for a DE

For equations you can't solve: find y, $y'$, $y''$, … at the start point from the equation itself, then write the Taylor series.

## Method
1. Put the start values in: get $y''$ (or $y'$).
2. **Differentiate the equation.** Products: product rule. $y^2$ gives $2y*y'$.
3. Put the values in again: the next derivative. Go on.
4. Write the series:
$$y=y(0)+y'(0)*x+(y''(0))/2!*x^2+(y'''(0))/3!*x^3+...$$

## Worked example
$y''+2x*y'-y=0$ with y = 1 and $y'=1$ at x = 0, up to $x^4$
1. x = 0: $y''=y-2x*y'=1$
2. Differentiate:
$$y'''+2x*y''+2y'-y'=0$$
At x = 0: $y'''=-y'=-1$
3. Again, with $y_4$ for the 4th derivative:
$$y_4+2x*y'''+2y''+y''=0$$
At x = 0: $y_4=-3y''=-3$
4. Into the series, $3/4!=1/8$:
**$$y=1+x+1/2*x^2-1/6*x^3-1/8*x^4+...$$**
+ Write each differentiated equation down before you put 0 in: it has its own mark.
! Putting x = 0 in first and then differentiating.
! Forgetting the factorials.
Start at x = a, not 0: powers of (x − a).

## Go on
[Work one out](solve:Further: Series Solution of a DE)
[Taylor series](note:FP1 2.1)
