ref: aqa H6, edexcel 8.1b, ocr 4.07c, mei Pa4
group: Hyperbolic Functions
find: hyperbolic identities equation solve hyperbolic equation Osborn's rule cosh^2 - sinh^2 = 1 cosh 2x sinh 2x prove identity from the definitions
find: aqa H7, solve the equation giving your answers as exact logarithms, prove that

# Hyperbolic Identities

$$cosh^2(x)-sinh^2(x)=1$$ given
$$sinh(2x)=2sinh(x)*cosh(x)$$
$$cosh(2x)=cosh^2(x)+sinh^2(x)$$
$$=2cosh^2(x)-1$$
$$=1+2sinh^2(x)$$
$$sech^2(x)=1-tanh^2(x)$$
$$"cosech"^2(x)=coth^2(x)-1$$

@ aqa edexcel
Given: the first three. **Not given: sech², cosech².** Divide the first by cosh²x or sinh²x to get them.
@ ocr mei
Only cosh²x − sinh²x = 1 is given.
@ all

## Osborn's rule
find: from trig identity to hyperbolic identity

Take the trig identity, change cos to cosh and sin to sinh, and **change the sign where two sines are multiplied** (tan² counts: it has sin²).
- sin(A + B) becomes
$$sinh(A+B)=sinh(A)*cosh(B)+cosh(A)*sinh(B)$$
- cos(A + B) becomes, with **+**,
$$cosh(A+B)=cosh(A)*cosh(B)+sinh(A)*sinh(B)$$
- It is a way to remember, not a proof.

## Prove one
find: prove using exponentials

$$cosh^2(x)-sinh^2(x)$$
1. The definitions:
$$=1/4*(e^x+e^(-x))^2-1/4*(e^x-e^(-x))^2$$
2. Square:
$$=1/4*(e^(2x)+2+e^(-2x))-1/4*(e^(2x)-2+e^(-2x))$$
3. Only the numbers are left:
$$=1/4×4=1$$
+ Start from one side, end at the other. $e^x*e^(-x)=1$ gives the numbers.

## Equations with an identity
find: solve cosh 2x - 3 sinh x = 3

$cosh(2x)=3sinh(x)+3$
1. $cosh(2x)=1+2sinh^2(x)$
2. $2sinh^2(x)-3sinh(x)-2=0$
3. $(2sinh(x)+1)(sinh(x)-2)=0$
4. sinh x = 2: x = **$ln(2+√5)$**
5. $sinh(x)=-1/2$: x = **$ln(1/2*(√5-1))$**

## Equations with exponentials
find: solve 4 cosh x - ... = using e^x, a cosh x + b sinh x = c

$5cosh(x)-3sinh(x)=5$
1. $(5/2-3/2)*e^x+(5/2+3/2)*e^(-x)=5$
2. $e^x+4e^(-x)=5$
3. Times $e^x$: $e^(2x)-5e^x+4=0$
4. $(e^x-1)(e^x-4)=0$
5. $e^x=1$ or 4: **x = 0 or ln 4**
+ a cosh x + b sinh x = c: go to exponentials. With squares or 2x: use an identity.
- cosh x = k: k < 1 no solution, k > 1 **two**, ±arcosh k.

## Go on
[Solve one](solve:Further: Hyperbolic Equation)
[Definitions](note:H1)
