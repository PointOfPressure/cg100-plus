ref: mei Nf1
boards: mei
group: Numerical Methods
option: mei Numerical Methods
find: Newton's forward difference interpolation formula Lagrange polynomial interpolating polynomial difference table mei Nf2 newtons lagranges
find: use Newton's forward difference interpolation formula, construct the interpolating polynomial, use Lagrange's method to find the quadratic through the points

# Polynomials Through Points

n + 1 points: one polynomial of degree n or less goes through them.
| | Newton | Lagrange |
|---|---|---|
| x values | **equally** spaced | any |
| one more point | add one term | start again |

Both formulas are given.

## Newton's forward differences
find: forward difference table

$$f(x)=f(x_0)+(x-x_0)/h*Δf(x_0)$$
$$+((x-x_0)*(x-x_1))/(2!*h^2)*Δ^2*f(x_0)+...$$
x = 0, 1, 2, 3 (h = 1):
| x | f | Δf | Δ²f | Δ³f |
|---|---|---|---|---|
| 0 | **2** | **1** | **6** | **6** |
| 1 | 3 | 7 | 12 | |
| 2 | 10 | 19 | | |
| 3 | 29 | | | |

Take the **top row**:
1. Put the numbers in:
$$f(x)=2+x+(6x(x-1))/2!+(6x(x-1)(x-2))/3!$$
2. $6/2!=3$ and $6/3!=1$:
$$=2+x+3x^2-3x+x^3-3x^2+2x$$
**$$=x^3+2$$**
+ nth differences all equal: a polynomial of degree n fits exactly.
! Forgetting h: each new factor (x − …) is divided by h, and by 2!, 3!, …

## Lagrange
find: Lagrange quadratic through three points

(1, 4), (2, 3), (4, 7). For each point: its y × a fraction that is 1 there and 0 at the others:
1. From (1, 4), y = 4:
$$4×((x-2)(x-4))/((1-2)(1-4))=4/3*(x-2)(x-4)$$
2. From (2, 3), y = 3:
$$3×((x-1)(x-4))/((2-1)(2-4))=-3/2*(x-1)(x-4)$$
3. From (4, 7), y = 7:
$$7×((x-1)(x-2))/((4-1)(4-2))=7/6*(x-1)(x-2)$$
4. Sum = **$x^2-4x+7$**
+ Check with the points: 4, 3, 7.

## Is it a good model?
find: extrapolation interpolation comment on the model

- Between the points (**interpolation**) it is usually good.
- Outside (**extrapolation**) it can go far wrong: a polynomial grows without limit.
- Nearly constant differences show which degree is enough.
- Slightly wrong data make higher differences jump about.

## Go on
[Work one out](solve:Further: Polynomial by Points)
