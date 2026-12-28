ref: aqa F3, edexcel 6.3
group: aqa F: Exponentials and logarithms, edexcel 6 Exponentials and logarithms
find: logarithm definition log base a natural log ln x graph of ln x inverse of e^x logs loga
find: sketch y = ln x, write as a logarithm, solve ln x = 3, domain of ln(x-2)

# Logarithms

$a^x=y$ means **$x=log_a(y)$**. The log is the **power**.
$2^5=32$, so $log_2(32)=5$.
- **ln x** is the log to base **e**. **log x** without a base is base **10**.
- They undo each other:
**$$ln(e^x)=x$$**
**$$e^(ln(x))=x$$**
the second for x > 0.

| Value | because |
|---|---|
| $log_a(1)=0$ | $a^0=1$ |
| $log_a(a)=1$ | $a^1=a$ |
| $log_a(1/a)=-1$ | $a^(-1)=1/a$ |

## The graph of ln x
find: reflection in y = x, asymptote x = 0, domain x > 0, sketch log graph

```fig 122
view 40 6 152 118 -3 5 -3 5
axes "" ""
plot x -3 5 grey dash
plot e^x -3 1.61 blue thick
plot ln(x) 0.05 5 red thick
dot 0 1 3 blue
dot 1 0 3 red
view
math 200 2 "y=e^x" blue
text 200 38 "y = ln x" red bold
text 200 62 "Mirror images in y = x"
text 200 84 "ln x: through (1, 0)," red
text 200 102 "asymptote x = 0, only x > 0" red
```
! You can't take the log of 0 or of a negative number. ln(x − 2) needs x > **2**.

## Solve with ln and e
find: solve ln(2x+1) = 3, solve e^(2x) = 7, take ln of both sides, exact answer

> $ln(2x+1)=3$
$$2x+1=e^3$$
**$$x=(e^3-1)/2$$**

> $4e^(2x)=28$
$$e^(2x)=7$$
$$2x=ln(7)$$
**$$x=1/2*ln(7)$$**
! First get $e^(2x)$ alone, then take ln.

## Go on
[Laws of logs](note:F4)
[Solve a to the x = b](note:F5)
[Search: logarithm](search:logarithm)
