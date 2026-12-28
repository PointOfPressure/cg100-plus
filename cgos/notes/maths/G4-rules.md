ref: aqa G4, edexcel 7.4
group: aqa G: Differentiation, edexcel 7 Differentiation
find: product rule quotient rule chain rule function of a function connected rates of change dy/du inverse function derivative dx/dy
find: differentiate x^2 sin x, differentiate (3x+1)^5, differentiate ln(x^2+1), the radius increases at a rate of, rate of change of volume

# Product, Quotient, Chain

**Product**, y = uv:
$$dy/dx=u*dv/dx+v*du/dx$$ learn
**Quotient**, $y=u/v$:
$$dy/dx=(v*du/dx-u*dv/dx)/v^2$$ given
**Chain**, y depends on u, u on x:
$$dy/dx=dy/du×du/dx$$ learn

## Which rule?
find: when to use the chain rule or product rule, recognise

| It looks like | Rule | Example |
|---|---|---|
| two things **times** | product | $x^2*sin(x)$ |
| a **fraction** | quotient | $e^x/(x+1)$ |
| something **inside** | chain | $(3x+1)^5$ |

## Chain rule
find: derivative of the outside times derivative of the inside, bracket to a power, e to the power of x squared, sin squared x

**The outside, with the inside left alone, × the derivative of the inside.**
| y | $dy/dx$ |
|---|---|
| $(3x+1)^5$ | $5(3x+1)^4×3$ |
| $e^(x^2)$ | $2x*e^(x^2)$ |
| $ln(x^2+1)$ | $(2x)/(x^2+1)$ |
| $sin^2(x)$ | $2sin(x)*cos(x)$ |
| $√(4-x^2)$ | $-x/√(4-x^2)$ |
**ln f(x)** always gives **$f'(x)/f(x)$**.
! $sin^2(x)$ is $(sin(x))^2$: the outside is the square. $sin(x^2)$ has the sin outside: $2x*cos(x^2)$.

## Product and quotient
find: worked examples, factorise the answer, stationary point of x e^x

> $y=x^2*e^(3x)$
1. $u=x^2$ and $v=e^(3x)$
2. Into the product rule:
$$dy/dx=x^2×3e^(3x)+2x×e^(3x)$$
3. Take out the common factor:
**$$=x*e^(3x)*(3x+2)$$**

> $y=x/(x^2+1)$
1. $u=x$ and $v=x^2+1$
2. Into the quotient rule:
$$dy/dx=(1(x^2+1)-x×2x)/(x^2+1)^2$$
3. Tidy the top:
**$$=(1-x^2)/(x^2+1)^2$$**
! The order at the top of the quotient rule matters: $v×du/dx$ comes first.
+ Take out the common factor when you then need $dy/dx=0$. $e^x$ is never 0.

## Connected rates of change
find: rate of change of radius, area, volume with time, dV/dt, sphere, balloon, cone, water level

> A sphere's volume grows at 50 cm³/s. How fast does r grow when r = 5 cm?
1. Known: $dV/dt=50$. Asked: $dr/dt$
2. The link is the volume:
$$V=4/3*πr^3$$
$$dV/dr=4πr^2=100π$$
3. The chain rule:
$$dr/dt=dr/dV×dV/dt=1/(100π)×50$$
4. = **0.159 cm/s**
+ Line 3 is the chain rule: write it with the letters first.
! "Decreasing at 3" means the rate is **−3**.

## Turn it over
find: dx/dy, derivative of inverse function, derivative of arcsin x, x given in terms of y

$$dy/dx=1/(dx/dy)$$ learn
> $x=sin(y)$
$$dx/dy=cos(y)$$
$$dy/dx=1/cos(y)=1/√(1-x^2)$$
That is the derivative of arcsin x.

## Go on
[Connected Rates of Change](solve:Connected Rates of Change)
[Implicit and parametric](note:G5)
[Search: differentiate](search:differentiate)
