ref: aqa H5, edexcel 8.5
group: aqa H: Integration, edexcel 8 Integration
find: integration by substitution integration by parts reverse chain rule change the limits u = dx = du integrate ln x integrate x cos x integrate x e^x choose u
find: use the substitution u = , using integration by parts, find the exact value of the integral, integrate twice by parts

# Substitution and By Parts

$$∫u*dv/dx*dx=u*v-∫v*du/dx*dx$$ given
| It looks like | Use |
|---|---|
| f'(x) stands beside f(x) | reverse chain rule |
| "use u = ..." or a root inside | **substitution** |
| $x*e^x " or " x*sin(x) " or " ln(x)$ | **parts** |
| a fraction with factors below | partial fractions |
| $sin^2(x) " or " cos^2(x) " or " tan^2(x)$ | an identity first |

## Substitution
find: worked example, u = root x, replace dx, change limits

> $∫_0^4 1/(1+√x)*dx$ with $u=√x$
1. x = u², so $dx/du=2u$ and **$dx=2u*du$**
2. **Limits:** x = 0 is u = 0, x = 4 is u = 2
3. Put it all in:
$$=∫_0^2 (2u)/(1+u)*du$$
4. Divide:
$$=∫_0^2 (2-2/(1+u))*du$$
5. Integrate:
$$=[2u-2ln|1+u|]_0^2$$
6. Put the ends in: **$4-2ln(3)$**
+ Change **all three**: the x's, the dx and the limits.
! Without limits, go back to x at the end.
No u given? Take what is under the root, in the bracket or in the power.

## By parts
find: integrate x e^(2x), which is u, LATE, choose dv/dx

> $∫x*e^(2x)*dx$
1. $u=x$ and $dv/dx=e^(2x)$
2. $du/dx=1$ and $v=1/2*e^(2x)$
3. Into the formula:
$$=1/2*x*e^(2x)-∫1/2*e^(2x)*dx$$
4. Integrate what is left:
**$$=1/2*x*e^(2x)-1/4*e^(2x)+c$$**
**Choose u:** the first of ln x, then a power of x, then the rest. x gets simpler when differentiated, ln x can't be integrated at once.
**With limits:** put them into uv as well.

## Integrate ln x
find: integral of ln x, x ln x - x

> $∫ln(x)*dx$
1. Write it as $1×ln(x)$: $u=ln(x)$ and $dv/dx=1$
2. $du/dx=1/x$ and $v=x$
$$=x*ln(x)-∫x×1/x*dx$$
3. Integrate what is left:
**$$=x*ln(x)-x+c$$**

## By parts twice
find: integrate x^2 e^x, x^2 sin x

> $∫x^2*e^x*dx$
1. $u=x^2$ and $v=e^x$:
$$=x^2*e^x-∫2x*e^x*dx$$
2. By parts again on the last one:
$$=x^2*e^x-2(x*e^x-e^x)+c$$
3. Take out the common factor:
**$$=e^x*(x^2-2x+2)+c$$**
! Keep the second one in a bracket: the minus belongs to all of it.

## Go on
[Integration by Substitution](solve:Integration by Substitution)
[Integration by Parts](solve:Integration by Parts)
[Standard integrals](note:H2)
