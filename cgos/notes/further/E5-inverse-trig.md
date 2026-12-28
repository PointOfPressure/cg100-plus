ref: aqa E5, edexcel 5.5, ocr 4.08g, mei Pc5
group: Further Calculus
find: inverse trigonometric functions differentiate arcsin arccos arctan sin^-1 cos^-1 tan^-1 derivative integral 1/sqrt(a^2-x^2) 1/(a^2+x^2) trigonometric substitution completing the square
find: aqa E6, edexcel 5.6, ocr 4.08h, mei Pc6, use the substitution x = a sin theta, show that the derivative of arcsin x is

# Inverse Trig Calculus

| y | $dy/dx$ |
|---|---|
| arcsin x | $1/√(1-x^2)$ |
| arccos x | $-1/√(1-x^2)$ |
| arctan x | $1/(1+x^2)$ |

| $f(x)$ | $∫f(x)*dx$ |
|---|---|
| $1/√(a^2-x^2)$ | $"arcsin"(x/a)$ |
| $1/(a^2+x^2)$ | $1/a*"arctan"(x/a)$ |

All five are **given**.

## Prove a derivative
find: derive the derivative of arcsin x, arctan x

1. y = arcsin x, so $sin(y)=x$
2. Differentiate: $cos(y)*dy/dx=1$, so $dy/dx=1/cos(y)$
3. $cos^2(y)=1-sin^2(y)=1-x^2$
4. $-π/2≤y≤π/2$, so cos y ≥ 0. Take the **positive root**:
**$$dy/dx=1/√(1-x^2)$$**
+ Step 4 is the mark people lose: say why it is the positive root.
For arctan: $tan(y)=x$, then $sec^2(y)*dy/dx=1$, and $sec^2(y)=1+x^2$

## Chain rule
find: differentiate arcsin 3x, arctan(x^2)

$$d/dx*("arctan"(x^2))=1/(1+x^4)×2x$$
$$d/dx*("arcsin"(3x))=3/√(1-9x^2)$$

## Integrals
find: integrate by completing the square, number in front of x^2

**Number before x²:** take it out first.
$∫1/(4x^2+9)*dx=1/4*∫1/(x^2+9/4)*dx$
$=1/4×2/3*"arctan"(2x/3)+c$ = **$1/6*"arctan"(2x/3)+c$**
**Complete the square:** $5-4x-x^2=9-(x+2)^2$, so
$∫1/√(5-4x-x^2)*dx="arcsin"((x+2)/3)+c$
**Split the top:**
$∫(2x+5)/(x^2+9)*dx=ln(x^2+9)+5/3*"arctan"(x/3)+c$
! Dividing by a for arcsin. Only arctan has $1/a$.

**By parts,** with 1 as the other factor:
$$∫"arctan"(x)*dx=x*" arctan"(x)-1/2*ln(1+x^2)+c$$
$$∫"arcsin"(x)*dx=x*" arcsin"(x)+√(1-x^2)+c$$

**"Hence" after a derivative:** find $∫2x*" arctan"(x)*dx$
1. The derivative, by the product rule:
$$d/dx*(x^2*" arctan"(x))=2x*" arctan"(x)+x^2/(1+x^2)$$
2. Integrate it all, turn it round:
$$∫2x*" arctan"(x)*dx=x^2*" arctan"(x)-∫x^2/(1+x^2)*dx$$
3. $x^2/(1+x^2)=1-1/(1+x^2)$, so
**$$=x^2*" arctan"(x)-x+"arctan"(x)+c$$**

## Substitutions
find: which substitution, x = a sin theta, x = a tan theta

| You see | Put | Because |
|---|---|---|
| $√(a^2-x^2)$ | $x=a*sin(θ)$ | $1-sin^2(θ)=cos^2(θ)$ |
| $a^2+x^2$ | $x=a*tan(θ)$ | $1+tan^2(θ)=sec^2(θ)$ |

$$∫_0^2 √(4-x^2)*dx$$
1. $x=2sin(θ)$, $dx=2cos(θ)*dθ$, limits 0 to $π/2$
2. In: $∫_0^(π/2) 4cos^2(θ)*dθ=∫_0^(π/2) 2(1+cos(2θ))*dθ$
3. Integrate:
**$$=[2θ+sin(2θ)]_0^(π/2)=π$$**
That is a quarter of a circle of radius 2.

## Go on
[Integrals](solve:Further: Integral, Mean, Volume)
[With x² − a²](note:H5)
