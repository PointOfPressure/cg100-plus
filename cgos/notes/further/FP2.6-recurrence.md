ref: edexcel FP2 6.1, ocr 8.01a, mei Xs2
boards: edexcel ocr mei
group: Recurrence Relations
option: edexcel FP2, ocr Additional Pure, mei Extra Pure
find: mei Xs1 Xs3 Xs4 Xs9
find: ocr 8.01b, ocr 8.01c, ocr 8.01d, ocr 8.01h, ocr 8.01i
find: recurrence relation first order second order auxiliary equation complementary function particular solution closed form u_(n+1) u_(n+2) edexcel D2 6.1 FP2 6.2 6.3 ocr 8.01f 8.01g mei Xs5 Xs6 Xs7 Xs8 recurrance difference equation
find: solve the recurrence relation to find a closed form for u_n, prove by induction that the closed form, long-term behaviour of the sequence

# Recurrence Relations

As for differential equations: **uₙ = complementary function + particular solution**. Constants last, from the first values.

## First order
find: u_(n+1) = a u_n + f(n)

$u_(n+1)=2u_n+3$, u₁ = 1
1. CF: $u_(n+1)=2u_n$ gives **$A*2^n$**
2. PS: try c. c = 2c + 3, c = −3
3. Together: $u_n=A*2^n-3$
4. u₁ = 1: 2A − 3 = 1, so A = 2
5. $2×2^n=2^(n+1)$:
**$$u_n=2^(n+1)-3$$**
! Finding A before the particular solution is added.

## What to try
find: particular solution trial f(n)

| f(n) | Try |
|---|---|
| constant | c |
| linear | cn + d |
| quadratic | $cn^2+dn+e$ |
| $k*r^n$ | $c*r^n$ |

It is already in the CF? **Multiply by n** (second order, double root: n²). For $u_(n+1)=u_n+f(n)$ a constant is in the CF: try cn.

## Second order
find: auxiliary equation m^2, u_(n+2) = a u_(n+1) + b u_n

$u_(n+2)=a*u_(n+1)+b*u_n$: put $m^2=am+b$
| Roots | CF |
|---|---|
| m₁ ≠ m₂ | $A*m_1^n+B*m_2^n$ |
| m twice | $(A+Bn)*m^n$ |
| $r(cos(θ)±i*sin(θ))$ | $r^n*(A*cos(nθ)+B*sin(nθ))$ |

**Example:** $u_(n+2)=5u_(n+1)-6u_n+4$, u₀ = 4, u₁ = 7
1. $m^2-5m+6=0$: 2 and 3
2. PS: c = 5c − 6c + 4, c = 2
3. $u_n=A*2^n+B*3^n+2$
4. u₀: A + B + 2 = 4
5. u₁: 2A + 3B + 2 = 7
6. A = B = 1:
**$$u_n=2^n+3^n+2$$**
+ Check u₂ both ways: $5×7-6×4+4=15$ and $4+9+2=15$.

## Prove it by induction
find: induction second order recurrence

First order: as always. **Second order:** show it for **two** first values, assume it for k **and** k + 1, prove it for k + 2.

## In the long run
find: limit steady state convergent divergent periodic oscillating monotonic

- The CF goes to 0 when every |m| < 1. Then uₙ tends to the particular solution.
- $u_(n+1)=g(u_n)$ with a limit L: **L = g(L)**.
Periodic :: comes back to the same values again and again
Oscillating :: goes up and down in turns
Monotonic :: only up, or only down

## Models
find: population growth model, savings, birth rate death rate, INT

"Grows by 5% a year, then 20 are taken": $u_(n+1)=1.05u_n-20$. Say what n and u₀ are. INT(x) cuts to a whole number: no closed form then.
@ edexcel

## f(n) beside uₙ
$u_(n+1)=f(n)*u_n$: write a few out,
$$u_n=f(n-1)...f(2)*f(1)*u_1$$
$u_(n+1)=(n+1)*u_n$ with u₁ = 1 gives n!
@ all

## Go on
[Work one out](solve:Further: Recurrence Relation)
[Induction](note:A1)
[Like differential equations](note:I2)
