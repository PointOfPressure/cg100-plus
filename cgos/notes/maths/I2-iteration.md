ref: aqa I2, edexcel 9.2
group: aqa I: Numerical methods, edexcel 9 Numerical methods
find: 9.3 iteration iterative formula x_n+1 = g(x_n) newton raphson newton-raphson cobweb staircase diagram converge diverge fixed point iterate
find: use the iterative formula to find x2 x3 x4, draw a cobweb diagram, explain why newton raphson fails, show that the equation can be rearranged

# Iteration, Newton-Raphson

$x_(n+1)=g(x_n)$: put x₁ in, put the answer in again, and so on. If it settles at a number α, then $α=g(α)$, a root of $x=g(x)$.
$$x_(n+1)=x_n-(f(x_n))/(f'(x_n))$$ given
That is **Newton-Raphson**, for f(x) = 0.
**On the calculator:** x₁, EXE, then the formula with Ans for x, and EXE again and again.

## Rearrange
find: show that x^3 + 2x - 5 = 0 can be written as x =, make x the subject

> $x^3+2x-5=0$
1. x³ alone: $x^3=5-2x$
2. Take the cube root:
**$$x=root(3,5-2x)$$**
3. With x₁ = 1.3:
$$x_2=root(3,5-2×1.3)=1.3389$$
Then x₃ = 1.3243 and x₄ = 1.3298. It goes to 1.328.
+ Keep all the digits in the calculator, and write as many as asked.

## Staircase
find: staircase diagram, how to draw, converges from one side

```fig 142
view 20 10 190 136 0 2.6 0 2.6
axes "" ""
line 0 0 2.6 2.6 grey
plot sqrt(x+2) 0 2.6 blue thick
step 1-
line 0.3 0 0.3 1.517 1.517 1.517 red
step 2-
line 1.517 1.517 1.517 1.875 1.875 1.875 red
step 3-
line 1.875 1.875 1.875 1.969 1.969 1.969 red
step 4-
line 1.969 1.969 1.969 1.992 1.992 1.992 red
step
view
text 200 24 "y = x" grey
text 200 42 "y = g(x)" blue bold
text 200 66 "g goes up: staircase"
step 1
cap From x₁ up to the curve: the height is x₂. Then across to the line y = x.
step 2-
cap Up (or down) to the **curve**, across to the **line**, again and again.
```

## Cobweb
find: cobweb diagram, spiral, oscillates about the root

```fig 142
view 20 10 190 136 0 2.6 0 2.7
axes "" ""
line 0 0 2.6 2.6 grey
plot 2.6-0.75*x-0.03*x^2 0 2.6 blue thick
step 1-
line 0.35 0 0.35 2.334 2.334 2.334 red
step 2-
line 2.334 2.334 2.334 0.686 0.686 0.686 red
step 3-
line 0.686 0.686 0.686 2.071 2.071 2.071 red
step 4-
line 2.071 2.071 2.071 0.918 0.918 0.918 red
step
view
text 200 24 "y = x" grey
text 200 42 "y = g(x)" blue bold
text 200 66 "g goes down: cobweb"
text 200 84 "x₁, x₂ ... lie left and"
text 200 100 "right of the root in turn"
step 1
cap Start on the x-axis at x₁. Always go to the curve first.
step 2-
cap The web closes in on the crossing: it converges.
```
It **converges** when the curve is less steep than y = x there: **$|g'(x)|<1$** near the root. Else each step goes further from the crossing: it **diverges**.
+ In your drawing, mark x₁, x₂, x₃ on the x-axis.

## Newton-Raphson
find: worked example, tangent, second approximation

> $f(x)=x^3+2x-5$ with $x_1=1.3$
1. Differentiate:
$$f'(x)=3x^2+2$$
2. Into the formula:
**$$x_2=1.3-(-0.203)/7.07=1.3287$$**
3. Again, with x₂: x₃ = **1.3283**
+ Write f'(x) and one line with the numbers in.

```fig 118
view 20 6 200 112 0.4 3.3 -2 7
axes "" ""
plot x^2-2 0.4 3 blue thick
line 1.8333 0 3 7 red thick
line 3 0 3 7 grey dash
line 1.8333 0 1.8333 1.3611 grey dash
line 1.4621 0 1.8333 1.3611 red
dot 3 7 3 red
dot 1.8333 1.3611 3 red
view
text 206 24 "Go down the tangent to"
text 206 40 "the axis: the next x."
text 212 66 "x₁ = 3, x₂ = 1.83,"
text 212 82 "x₃ = 1.46, root 1.41"
```

## When Newton-Raphson fails
find: explain why x1 = cannot be used, stationary point, horizontal tangent, divide by zero

- **$f'(x_1)=0$**, a stationary point: the tangent is **horizontal** and never meets the axis (dividing by 0).
- **x₁ close to a turning point:** the tangent goes far away, perhaps to another root.
- The next x lies outside the domain, such as ln of a negative number.

## Go on
[Root: Sign Change, Iteration](solve:Root: Sign Change, Iteration)
[Search: recursion](search:recursion)
[Root by sign change](note:I1)
