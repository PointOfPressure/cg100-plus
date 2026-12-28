ref: aqa H3, edexcel 8.3, ocr 4.07e, mei Pa6
group: Hyperbolic Functions
find: inverse hyperbolic functions arsinh arcosh artanh logarithmic form sinh^-1 cosh^-1 tanh^-1 domain range derive logs ocr 4.07f mei Pa7 edexcel 8.4
find: aqa H4, prove that arsinh x = ln(x + sqrt(x^2 + 1)), express in the form of a natural logarithm

# Inverse Hyperbolics

| | As a logarithm | Domain |
|---|---|---|
| arsinh x | $ln(x+√(x^2+1))$ | all x |
| arcosh x | $ln(x+√(x^2-1))$ | x ≥ 1 |
| artanh x | $1/2*ln((1+x)/(1-x))$ | −1 < x < 1 |

The log forms are given. The **proof** may be asked. arsinh x is also written $sinh^(-1)(x)$: that is not $1/sinh(x)$.
Range: arcosh x **≥ 0**; the other two take every value.
```fig 130
view 60 4 300 126 -4 4 -2 2.07
axes
step 1
plot ln(x+sqrt(x^2+1)) -4 4 blue thick
cap arsinh x
step 2
plot ln(x+sqrt(x^2-1)) 1 4 blue thick
dot 1 0
cap arcosh x: starts at (1, 0)
step 3
plot 0.5*ln((1+x)/(1-x)) -0.96 0.96 blue thick
line 1 -2 1 2 red dash
line -1 -2 -1 2 red dash
cap artanh x: asymptotes x = ±1
```

## Prove arsinh
find: derive the logarithmic form of arsinh x

1. y = arsinh x, so
$$x=sinh(y)=1/2*(e^y-e^(-y))$$
2. Times $2e^y$, a quadratic in $e^y$:
$$e^(2y)-2x*e^y-1=0$$
3. The formula:
$$e^y=(2x±√(4x^2+4))/2=x±√(x^2+1)$$
4. $√(x^2+1)>x$, so the minus sign would make $e^y$ negative: impossible
5. Take ln:
**$$y=ln(x+√(x^2+1))$$**
+ Step 4 in words has its own mark.

## Prove arcosh
find: derive the logarithmic form of arcosh x

The same with +1: $e^y=x±√(x^2-1)$. The two are 1 over each other, so their logs are ±. arcosh is the one with **y ≥ 0**: take +.

## Prove artanh
find: derive the logarithmic form of artanh x, coth^-1 x arcoth

1. y = artanh x, so
$$x=tanh(y)=(e^(2y)-1)/(e^(2y)+1)$$
2. $x(e^(2y)+1)=e^(2y)-1$
3. $e^(2y)$ on one side: $1+x=e^(2y)*(1-x)$
$$e^(2y)=(1+x)/(1-x)$$
4. Take ln, halve:
**$$y=1/2*ln((1+x)/(1-x))$$**

**arcoth x**, for |x| > 1:
$$1/2*ln((x+1)/(x-1))$$
The same way from $x=(e^(2y)+1)/(e^(2y)-1)$.

## Values
- $"arsinh"(3/4)=ln(3/4+5/4)$ = **ln 2**
- $"arcosh"(5/3)=ln(5/3+4/3)$ = **ln 3**
- $"artanh"(1/2)$ = **$1/2*ln(3)$**
- $cosh(x)=5/3$ has **two** solutions: x = ±ln 3. arcosh gives only the positive one.

## Derivatives
find: differentiate arsinh x, prove the derivative of arsinh

| y | $dy/dx$ |
|---|---|
| arsinh x | $1/√(x^2+1)$ |
| arcosh x | $1/√(x^2-1)$ |
| artanh x | $1/(1-x^2)$ |

@ aqa edexcel
These are given.
@ ocr mei
These are not given.
@ all

**Proof** for arsinh:
1. $sinh(y)=x$
2. Differentiate: $cosh(y)*dy/dx=1$
3. $cosh(y)=+√(1+x^2)$, as cosh is never negative:
**$$dy/dx=1/√(1+x^2)$$**

## Go on
[Work one out](solve:Further: sinh, cosh, tanh)
[Integrals](note:H5)
