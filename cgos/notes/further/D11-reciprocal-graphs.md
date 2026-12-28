ref: aqa D11
boards: aqa
group: Further Algebra and Functions
find: graph of y=1/f(x) reciprocal graph sketch asymptotes maximum becomes minimum
find: given the graph of y = f(x) sketch the graph of y = 1/f(x)

# Graph of y = 1/f(x)

Zeros of f become **vertical asymptotes**. Where f is ±1 the two graphs meet. A minimum of f becomes a maximum of $1/f(x)$, and the other way round. The sign stays the same.

## See it
$f(x)=x^2-4x+3$, with $1/f(x)$ in red:
```fig 150
view 50 4 310 146 -2 6 -4 4
axes
plot x^2-4*x+3 -0.24 4.24 blue
plot 1/(x^2-4*x+3) -2 0.87 red thick
plot 1/(x^2-4*x+3) 1.14 2.86 red thick
plot 1/(x^2-4*x+3) 3.12 6 red thick
line 1 -4 1 4 grey dash
line 3 -4 3 4 grey dash
dot 2 -1 3
```
The minimum (2, −1) of f is a maximum (2, −1) of $1/f(x)$.

## What turns into what
| $f(x)$ | $1/f(x)$ |
|---|---|
| = 0 at x = a | vertical asymptote x = a |
| → ±∞ | → 0: the x-axis is an asymptote |
| vertical asymptote | reaches 0 there (left out of the graph) |
| → L as x → ±∞ | $→1/L$ |
| minimum (p, q), q ≠ 0 | $"maximum "(p,1/q)$ |
| increasing | decreasing |
| crosses the y-axis at c | $"crosses at "*1/c$ |

## Marks on a sketch
+ Asymptotes dashed, with their equations.
+ Turning points and intercepts with coordinates.
+ Each branch clearly bends towards its asymptote, not away.

## Go on
[Modulus graphs](note:D10)
[Rational functions](note:D12)
