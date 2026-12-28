ref: mei Ne1
boards: mei
group: Numerical Methods
option: mei Numerical Methods
find: mei NQ1 NQ2
find: solution of equations roots bisection false position linear interpolation secant method fixed point iteration Newton-Raphson relaxation staircase cobweb diagram mei Ne2 Ne3 Ne4 Ne5 newton raphson
find: use the secant method, use the method of false position, explain why the iteration fails to converge, use a relaxed iteration with λ =

# Solving Equations

| Method | Next value | Needs |
|---|---|---|
| bisection | middle of a and b | a change of sign |
| false position | where the chord meets the x-axis | a change of sign |
| secant | the same, with the **last two** values | two starts |
| Newton-Raphson | where the tangent meets the axis | f′, one start |
| fixed point | $x_(n+1)=g(x_n)$ | x = g(x) |

## See them
$x^3+x-3=0$, root 1.213 412:
```fig 140
step 1-3
view 20 4 280 126 0.7 2.1 -2.5 8
axes "x" "y"
plot x^3+x-3 0.75 2.05 blue thick
step 1
line 1 0 1 -1 red
line 2 0 2 7 red
line 1.5 0 1.5 1.875 red dash
line 1.25 0 1.25 0.203 red dash
cap **Bisection:** f(1) < 0 < f(2). f(1.5) = 1.875 > 0: root in 1 to 1.5. Then 1.25
step 2
line 1 -1 2 7 red
dot 1.125 0 3 red
cap **False position, secant:** the chord from (1, −1) to (2, 7) gives 1.125
step 3
line 1.4615 0 2 7 red
line 1.4615 0 1.4615 1.583 red dash
line 1.2478 0 1.4615 1.583 red
cap **Newton-Raphson** from 2: tangents give 1.4615, 1.2478, 1.2142
step 4
view 20 4 220 126 0 1.8 0 1.8
axes "x" "y"
plot x 0 1.7 grey
plot (3-x)^(1/3) 0 1.7 blue thick
line 0.3 0 0.3 1.3925 1.3925 1.3925 1.3925 1.1714 1.1714 1.1714 1.1714 1.2228 1.2228 1.2228 red
cap **Fixed point** x = ∛(3 − x) from 0.3: a cobweb, 1.392, 1.171, 1.223, …
```

## The formulas
find: secant method formula false position formula spreadsheet

$$x_2=(x_0*f(x_1)-x_1*f(x_0))/(f(x_1)-f(x_0))$$ learn
$$x_(n+1)=x_n-f(x_n)/f'(x_n)$$ given
- **False position:** keep the two ends with **opposite signs**.
- **Secant:** always the two newest: 1, 2, 1.125, 1.1780, 1.2156, 1.2134.

## Does a fixed point iteration converge?
find: gradient of g(x) at the root staircase cobweb converge diverge

g′ at the root:
| g′(root) | |
|---|---|
| between −1 and 1 | converges; the nearer to 0, the faster |
| 0 | faster than first order |
| below −1 or above 1 | diverges |
| positive, negative | staircase, cobweb |

- $g(x)=root(3,3-x)$: $g'=-0.23$, fast.
- $g(x)=3-x^3$: $g'=-4.4$: 1, 2, −5, 128: diverges.

## Relaxation
find: relaxed iteration lambda accelerate convergence

$$x_(n+1)=(1-λ)*x_n+λ*g(x_n)$$ given
It can speed an iteration up, or make a divergent one converge. $g(x)=3-x^3$ with λ = 0.2 from 1: 1.2, 1.2144, 1.2133, 1.2134.
+ Its gradient is $1-λ+λg'$: good when that is near 0. Here 0.8 − 0.2 × 4.417 = −0.08.

## Compare
find: relative merits of the methods failure

| | For | Against |
|---|---|---|
| bisection | always works, error halves | slow |
| false position | always works | one end can stay: slow |
| secant | fast, no f′ | can leave the interval, f values nearly equal |
| Newton-Raphson | very fast: second order | fails near f′ = 0, may find another root |
| fixed point | easy | first order, may diverge |

Bisection from width 1 to error below 0.0005: $(1/2)^(n+1)<0.0005$, n = 10 steps.

## Prove the accuracy
find: justify the accuracy, correct to 3 decimal places change of sign

1.213 to 3 d.p.: f(1.2125) = −0.0049 < 0 < f(1.2135) = 0.0005, and f is continuous.
! Two iterates that agree to 3 places. That is good evidence, not a proof.

## Go on
[Work one out](solve:Further: Root by Iteration)
[Order of convergence](note:NU7)
