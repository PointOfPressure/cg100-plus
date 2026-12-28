ref: aqa H5, edexcel 8.5, ocr 4.08h, mei Pa8
group: Hyperbolic Functions
find: integral 1/sqrt(x^2+a^2) 1/sqrt(x^2-a^2) hyperbolic substitution arsinh arcosh complete the square x = a sinh u
find: use the substitution x = sinh u, show that the integral is ln

# Integrals with x² ± a²

| f(x) | $∫f(x)*dx$ |
|---|---|
| $1/√(x^2+a^2)$ | $"arsinh"(x/a)$ |
| $1/√(x^2-a^2)$ | $"arcosh"(x/a)$ |
| $1/(a^2-x^2)$ | $1/a*"artanh"(x/a)$ |

The second needs x > a.

@ aqa edexcel
Given, also as logarithms.
@ ocr mei
The two with roots are given, also as logarithms. The third is not: use partial fractions.
@ all
The minus on x² **under a root** is arcsin; a² + x² **without** a root is arctan.

## Examples
find: complete the square, exact value as a logarithm

1. The first line of the table, a = 3:
$∫_0^4 1/√(x^2+9)*dx=["arsinh"(x/3)]_0^4$
$="arsinh"(4/3)=ln(4/3+5/3)$ = **ln 3**
2. Complete the square: $x^2+4x+13=(x+2)^2+9$
$∫1/√(x^2+4x+13)*dx$ = **$"arsinh"((x+2)/3)+c$**
3. Take the 4 out: $√(4x^2-1)=2√(x^2-1/4)$
$∫1/√(4x^2-1)*dx$ = **$1/2*"arcosh"(2x)+c$**
! Forgetting the $1/2$ when there is a number in front of x².
+ $(x+5)/√(x^2+9)$ splits in two: $√(x^2+9)+5*"arsinh"(x/3)+c$

## Substitutions
find: which substitution hyperbolic, integrate sqrt(x^2+1)

| You see | Put | Because |
|---|---|---|
| $√(x^2+a^2)$ | x = a sinh u | $sinh^2(u)+1=cosh^2(u)$ |
| $√(x^2-a^2)$ | x = a cosh u | $cosh^2(u)-1=sinh^2(u)$ |

$$∫√(x^2+1)*dx$$
1. x = sinh u, so $dx=cosh(u)*du$ and the root is cosh u:
$=∫cosh^2(u)*du=1/2*∫(cosh(2u)+1)*du$
2. Integrate: $1/4*sinh(2u)+1/2*u+c$
3. Double angle: $1/2*sinh(u)*cosh(u)+1/2*u+c$
4. Back to x:
**$$=1/2*x*√(x^2+1)+1/2*"arsinh"(x)+c$$**
+ Change the limits to u, or go back to x. Not both.

## Go on
[Work one out](solve:Further: Integral, Mean, Volume)
[arcsin and arctan](note:E5)
[Inverses as logs](note:H3)
