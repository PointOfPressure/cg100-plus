ref: aqa H2, edexcel 8.2, ocr 4.07d, mei Pa5
group: Hyperbolic Functions
find: differentiate integrate hyperbolic functions derivative of sinh cosh tanh sech cosech coth integral signs
find: find dy/dx for y = , find the integral of sinh^2 x

# Hyperbolic Calculus

| y | $dy/dx$ |
|---|---|
| $sinh(x)$ | $cosh(x)$ |
| $cosh(x)$ | $+sinh(x)$ |
| $tanh(x)$ | $sech^2(x)$ |
| $sech(x)$ | $-sech(x)*tanh(x)$ |
| $"cosech"(x)$ | $-"cosech"(x)*coth(x)$ |
| $coth(x)$ | $-"cosech"^2(x)$ |

! −sinh x for cosh x. There is no minus here, unlike cos x.
@ aqa
Only tanh is given. The first two must be known.
@ edexcel
sinh, cosh and tanh are given. The last three are not.
@ ocr mei
None of these is given. Learn the first three.
@ all

## Integrals
| f(x) | $∫f(x)*dx$ |
|---|---|
| $sinh(x)$ | $cosh(x)$ |
| $cosh(x)$ | $sinh(x)$ |
| $tanh(x)$ | $ln(cosh(x))$ |
| $coth(x)$ | $ln(abs(sinh(x)))$ |
| $sech^2(x)$ | $tanh(x)$ |

## Powers and products
find: integrate sinh^2 x, cosh^2 x, sinh^3 x, e^x sinh x

| Integral | Use |
|---|---|
| $sinh^2(x)$ | $1/2*(cosh(2x)-1)$ |
| $cosh^2(x)$ | $1/2*(cosh(2x)+1)$ |
| $tanh^2(x)$ | $1-sech^2(x)$ |
| $sinh^3(x)$ | $sinh(x)*(cosh^2(x)-1)$ |
| $e^x*sinh(x)$ | $1/2*(e^(2x)-1)$ |

- $sinh^3(x)$: then put u = cosh x.
- $e^x*sinh(x)$: from the exponential form.
- x cosh x: by parts,
$$∫x*cosh(x)*dx=x*sinh(x)-cosh(x)+c$$
From the first line:
$$∫sinh^2(x)*dx=1/4*sinh(2x)-x/2+c$$

## Differentiate
Chain and product rule as always.
- tanh 3x: $3sech^2(3x)$
- x sinh²x: $sinh^2(x)+2x*sinh(x)*cosh(x)$
**Prove one:**
$$d/dx*(1/2*(e^x+e^(-x)))=1/2*(e^x-e^(-x))$$
which is sinh x.

## Go on
[Work one out](solve:Further: sinh, cosh, tanh)
[Integrals with roots](note:H5)
[Identities](note:H6)
