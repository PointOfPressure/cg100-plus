ref: aqa G1, edexcel 7.1
group: aqa G: Differentiation, edexcel 7 Differentiation
find: differentiation from first principles gradient of a curve derivative limit chord tangent second derivative rate of change concave convex point of inflection differenciation
find: differentiate from first principles, prove from first principles that the derivative of x^3, sketch the gradient function, find the range where the curve is concave

# First Principles, f' and f''

The **derivative** $f'(x)$ is
$$lim(h→0, (f(x+h)-f(x))/h)$$ given
**$dy/dx$** or $f'(x)$ is the **gradient of the tangent** at x, the rate at which y changes with x. The chord from x to x + h gets closer and closer to the tangent as h → 0.

```fig 138
slider H 2 0.1 3 0.1 "h"
view 14 6 210 116 -0.6 4.4 -0.6 6
axes "" ""
plot 0.3*x^2+0.6 -0.6 4.2 blue thick
line -0.4 0.06 3.6 2.46 grey dash
line 0 0.9-(0.6+0.3*H) 4.3 0.9+(3.3)*(0.6+0.3*H) red thick
dot 1 0.9 3
dot 1+H 0.3*(1+H)^2+0.6 3 red
view
text 220 20 "y = 0.3x² + 0.6" blue
text 220 40 "tangent at x = 1:"
text 220 56 "gradient 0.6"
num 220 82 "chord: " 0.6+0.3*H 3
```

## Differentiate from first principles
find: worked example x^2 x^3, show every step, limit as h tends to 0

> $f(x)=x^3$
1. Into the formula:
$$(f(x+h)-f(x))/h=((x+h)^3-x^3)/h$$
2. Multiply out:
$$=(x^3+3x^2*h+3x*h^2+h^3-x^3)/h$$
3. x³ cancels, divide by h:
$$=3x^2+3xh+h^2$$
4. As h → 0, this → 3x²:
**$$f'(x)=3x^2$$**
! Don't put h = 0 while h is at the bottom. Cancel h first.
+ The last mark needs the words **"as h → 0"** (a limit), with f'(x) = at the end.

## sin x and cos x
find: first principles sin x, cos x, small angle, compound angle

> $f(x)=sin(x)$
1. Into the formula:
$$(sin(x+h)-sin(x))/h$$
2. Expand $sin(x+h)$:
$$=(sin(x)*cos(h)+cos(x)*sin(h)-sin(x))/h$$
3. Sort by sin x and cos x:
$$=sin(x)×(cos(h)-1)/h+cos(x)×sin(h)/h$$
4. As h → 0:
$$(cos(h)-1)/h→0$$
$$sin(h)/h→1$$
5. So **$f'(x)=cos(x)$**

For cos x the same way:
$$cos(x)×(cos(h)-1)/h-sin(x)×sin(h)/h$$
which → **−sin x**.

## Second derivative, convex, concave
find: f''(x), concave up concave down, point of inflection, change of concavity, rate of change of the gradient

**$f''(x)$** or $d^2*y/dx^2$ is the rate at which the gradient changes.
```fig 108
view 14 8 150 90 -1.5 1.5 -0.2 2
plot 0.8*x^2+0.1 -1.5 1.5 blue thick
view 190 8 330 90 -1.5 1.5 -0.2 2
plot 1.8-0.8*x^2 -1.5 1.5 red thick
view
text 82 20 "convex" c blue bold
text 82 36 "f'' ≥ 0" c blue
text 260 72 "concave" c red bold
text 260 88 "f'' ≤ 0" c red
text 82 102 "chords lie above" c
text 260 104 "chords lie below" c
```
**Point of inflection:** the curve changes from one to the other, so **f'' changes sign** there.
! f'' = 0 is not enough: $y=x^4$ has $f''(0)=0$, but no inflection. Test f'' on both sides.
An inflection need not be a stationary point.

## Sketch f' from f
find: gradient function graph, sketch the graph of the derivative

| y = f(x) | y = f'(x) |
|---|---|
| goes up | above the x-axis |
| goes down | below the x-axis |
| stationary | crosses or touches the axis: 0 |
| inflection | a maximum or minimum of f' |

```fig 128
view 20 4 170 64 -2.2 2.2 -2.6 2.6
axes "" "f"
plot x^3-3*x -2.1 2.1 blue thick
dot -1 2 3 red
dot 1 -2 3 red
view 20 68 170 126 -2.2 2.2 -4 8
axes "" "f'"
plot 3*x^2-3 -1.9 1.9 green thick
dot -1 0 3 red
dot 1 0 3 red
view
text 190 30 "f goes up, down, up."
text 190 90 "f' is +, −, +. It is 0"
text 190 106 "under each turning point."
```

## Go on
[Gradient from First Principles](solve:Gradient from First Principles)
[Standard derivatives](note:G2)
[Stationary points](note:G3)
