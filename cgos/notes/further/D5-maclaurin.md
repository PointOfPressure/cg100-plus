ref: aqa D5, edexcel 4.5, ocr 4.08a, mei Ps3
group: Further Algebra and Functions
find: mei Ps4 Ps5
find: ocr 4.08b
find: maclaurin series expansion power series general term standard series range of validity McLaurin mclaurin macluarin approximation
find: aqa D6, edexcel 4.6, find the first three non-zero terms in the series expansion of, in ascending powers of x

# Maclaurin Series

$$f(x)=f(0)+x*f'(0)+x^2/2!*f''(0)+...$$ given
The next is $x^3/3!*f'''(0)$. The general term is $x^r/r!*f^((r))(0)$. For a mixture of known functions, use the **known series** instead.

## The known series
find: series for e^x ln(1+x) sin x cos x (1+x)^n, values of x for which it is valid

All are given. You must know when they are **valid**.
$$e^x=1+x+x^2/2!+...+x^r/r!+...$$
Valid for all x.
$$sin(x)=x-x^3/3!+x^5/5!-...$$
$$cos(x)=1-x^2/2!+x^4/4!-...$$
Both valid for all x (radians).
$$ln(1+x)=x-x^2/2+x^3/3-...$$
Valid for −1 < x ≤ 1.
$$(1+x)^n=1+nx+(n(n-1))/2!*x^2+...$$
Valid for −1 < x < 1; for all x if n is 1, 2, 3 …

@ edexcel
$$"arctan"(x)=x-x^3/3+x^5/5-...$$ given
Valid for −1 ≤ x ≤ 1.
@ all
For ln(1 + 3x) put 3x for x everywhere: valid for −1 < 3x ≤ 1, so $-1/3<x≤1/3$. Its general term:
$$(-1)^(r+1)*(3^r*x^r)/r$$

## See it
More terms fit sin x further out:
```fig 130
slider N 2 1 4 1 "Number of terms"
view 10 6 350 126 -7 7 -2.5 2.5
axes
plot sin(x) -7 7 grey thick
plot x-int((N+2)/4)*x^3/6+int((N+1)/4)*x^5/120-int(N/4)*x^7/5040 -7 7 red
```

## By differentiating
find: find f'(0) f''(0), show that the series is

$f(x)=ln(1+sin(x))$:
1. f(0) = 0
2. $f'(x)=cos(x)/(1+sin(x))$, so $f'(0)=1$
3. $f''(x)=-1/(1+sin(x))$, so $f''(0)=-1$
4. $f'''(x)=cos(x)/(1+sin(x))^2$, so $f'''(0)=1$
5. Into the formula:
**$$f(x)=x-x^2/2+x^3/6+...$$**
! Leaving out the factorial: the x³ term is $f'''(0)/3!$

## By combining
find: product of two series, compound function

$e^(2x)*cos(x)$ up to x³:
1. $e^(2x)=1+2x+2x^2+4/3*x^3+...$
2. $cos(x)=1-x^2/2+...$
3. Multiply, keep powers up to x³:
**$$1+2x+3/2*x^2+1/3*x^3$$**
+ Write (2x)² with its bracket: 4x², not 2x².

## Go on
[Work one out](solve:Further: Maclaurin Series)
@ aqa edexcel
[Limits](note:D7)
@ all
[Two-term binomial](search:binomial expansion)
