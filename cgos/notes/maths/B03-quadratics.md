ref: aqa B3, edexcel 2.3
group: aqa B: Algebra and functions, edexcel 2 Algebra and functions
find: quadratic quadratics parabola roots vertex turning point line of symmetry discriminant completing the square quadratic formula discriminent quadradic
find: find the range of values of k, equal roots, no real roots, real roots, distinct, minimum value

# Quadratics

For $ax^2+bx+c=0$:
$$x=(-b±sqrt(b^2-4ac))/(2a)$$ learn
**Discriminant** $b^2-4ac$:
| $b^2-4ac$ | Roots |
|---|---|
| more than 0 | two different real roots |
| equal to 0 | one repeated (equal) root |
| less than 0 | no real roots |
! "Real roots" means $b^2-4ac≥0$. "Distinct" means $b^2-4ac>0$.

## What it looks like
find: sketch the graph of a quadratic, where does it cross the axes, u shape n shape

```fig 122
view 10 8 110 92 -1 5 -2 6
axes
plot (x-1)*(x-3) -0.6 4.6 blue thick
dot 1 0 3 red
dot 3 0 3 red
view 130 8 230 92 -1 5 -2 6
axes
plot (x-2)^2 -0.4 4.4 blue thick
dot 2 0 3 red
view 250 8 350 92 -1 5 -2 6
axes
plot (x-2)^2+1.5 0 4 blue thick
view
text 60 108 "b² − 4ac > 0" c
text 180 108 "b² − 4ac = 0" c
text 300 108 "b² − 4ac < 0" c
```
- a > 0: a U shape, with a **minimum**. a < 0: upside down, with a **maximum**.
- It crosses the y-axis at c. It crosses the x-axis at the roots.
- Line of symmetry: $x=-b/(2a)$, half way between the roots.

## Complete the square
find: completing the square, write in the form a(x+b)^2+c, vertex coordinates, least value, greatest value

$$x^2+bx=(x+b/2)^2-(b/2)^2$$ learn
> Example: $2x^2-12x+7$
1. Take the 2 out of the x terms:
$$=2(x^2-6x)+7$$
2. Half of −6 is −3:
$$=2((x-3)^2-9)+7$$
3. Multiply out:
**$$=2(x-3)^2-11$$**
4. So the vertex is (3, −11), the least value is −11, the line of symmetry is x = 3.
! The x of the vertex has the **opposite sign** to the one in the bracket.
+ "Explain why there are no real roots": the least value is above 0, so the curve never meets the x-axis.

## Find k from the number of roots
find: find the possible values of k, set of values of k, for which the equation has real roots, does not intersect

> $x^2+kx+(k+3)=0$ has two distinct real roots. Find the range of k.
1. a = 1, b = k, $c=k+3$
2. Two distinct roots: $b^2-4ac>0$
$$k^2-4(k+3)>0$$
3. Multiply out and factorise:
$$k^2-4k-12>0$$
$$(k-6)(k+2)>0$$
4. U shape, above 0 outside the roots: **k < −2 or k > 6**
+ Write the inequality in the discriminant **before** you solve it.
! If the x² has a letter, such as kx², check k = 0 by itself: then it is not a quadratic.

## Hidden quadratics
find: quadratic in disguise, quadratic in e^x, quadratic in sin x, let u =, x^4, reducible to a quadratic

One part is the square of another. Call the smaller one u.
| Equation | u |
|---|---|
| $x^4-5x^2+4=0$ | $x^2$ |
| $x-7√x+10=0$ | $√x$ |
| $e^(2x)-5e^x+6=0$ | $e^x$ |
| $2sin^2(x)-sin(x)-1=0$ | $sin(x)$ |

> $e^(2x)-5e^x+6=0$
1. Let $u=e^x$:
$$u^2-5u+6=0$$
$$u=2 " or " u=3$$
2. Back to x:
$$e^x=2 " or " e^x=3$$
**$$x=ln(2) " or " x=ln(3)$$**
! Go back to x. And throw out what can't be: $e^x$ is always above 0, sin x is between −1 and 1. Say so.

## Go on
[Discriminant: How Many Roots](solve:Discriminant: How Many Roots)
[Search: complete the square](search:complete the square)
[Quadratic inequalities](note:B5)
