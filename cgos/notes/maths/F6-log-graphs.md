ref: aqa F6, edexcel 6.6
group: aqa F: Exponentials and logarithms, edexcel 6 Exponentials and logarithms
find: logarithmic graphs straight line reduce to linear form y = ax^n y = kb^x estimate parameters log y against log x log y against x
find: explain why the graph is a straight line, use the graph to find the values of a and n, gradient and intercept, plot log10 y

# Straight Lines from Logs

| Model | $y=ax^n$ | $y=kb^x$ |
|---|---|---|
| Take logs | $log(a)+n*log(x)$ | $log(k)+x*log(b)$ |
| Plot log y against | **log x** | **x** |
| Gradient | **n** | **log b** |
| Intercept | **log a** | **log k** |

```fig 118
view 24 14 150 90 0 5 0 5
axes "log x" "log y"
line 0 1.5 4.6 4.4 blue thick
view 206 14 332 90 0 5 0 5
axes "x" "log y"
line 0 1.5 4.6 4.4 red thick
view
math 36 16 "y=ax^n" blue
math 218 16 "y=kb^x" red
text 28 79 "log a"
text 210 79 "log k"
text 90 111 "x is logged too" c
text 270 111 "x stays x" c
```

## Show it is a straight line
find: show that log y = , explain why linear, compare with y = mx + c

> $y=ax^n$
1. Take logs, then split the product:
$$log(y)=log(a)+log(x^n)$$
2. The power comes down:
**$$log(y)=n*log(x)+log(a)$$**
3. This is $Y=m*X+c$ with $Y=log(y)$, $X=log(x)$, m = n and $c=log(a)$.

## Find the numbers
find: line passes through, find a and n, find k and b, undo the log

> log₁₀ y against x: a line through (0, 0.7) and (5, 1.9)
1. The gradient is log b:
$$(1.9-0.7)/5=0.24$$
**$$b=10^0.24=1.74$$**
2. The intercept is log k:
**$$k=10^0.7=5.01$$**
3. Together:
**$$y=5.01×1.74^x$$**
**From a table:** work out the logs, plot them, draw one straight line through the middle of the points. Gradient from two points **on the line**, far apart.
! The intercept is log k, **not** k. Undo it with $10^x$ (or $e^x$ if ln was used).
! Read the intercept only where the horizontal axis is 0. Else use a point.

## With a level: T = 25 − Ae⁻ᵏᵗ
find: linearise cooling model, ln(21 - T) against t, rearrange to obtain ln, show that ln(c - y) = -kt + ln A

> $T=25-A*e^(-kt)$
1. The e part alone:
$$A*e^(-kt)=25-T$$
2. Take ln:
$$ln(25-T)=ln(A)+ln(e^(-kt))$$
**$$=ln(A)-kt$$**
3. Plot ln(25 − T) against t: the gradient is **−k**, the intercept **ln A**
**The line through (0, 3) and (15, 0):**
$$A=e^3=20.1$$
$$k=3/15=0.2$$
At t = 0: $T=25-20.1=4.9$.

## What the numbers mean
find: interpret the value of b, interpret k in context

k (or A): the value at the start, x = 0. b: what y is multiplied by when x goes up by 1. b = 1.74 is a **74% increase** each time.

## Go on
[Exponential Model](solve:Exponential Model)
[Laws of logs](note:F4)
[Growth and decay](note:F7)
