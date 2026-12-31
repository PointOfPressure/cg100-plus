<!-- OCR A's (H240) and OCR B (MEI)'s (H640): printed on pages 2 and 3 of every question paper, checked against H240/02 June 2023 and
     H640/02 June 2023. "@ ocr" and "@ mei": what only one of the two prints -->
## Arithmetic series
$$S_n=1/2*n(a+l)=1/2*n"{"2a+(n-1)d"}"$$
[Arithmetic Series](open:arithmetic)

## Geometric series
$$S_n=(a(1-r^n))/(1-r)$$
$$S_∞=a/(1-r)$$
for $|r|<1$
[Geometric Series](open:geometric)

## Binomial series
$$(a+b)^n=a^n+col(n,1)*a^(n-1)*b+col(n,2)*a^(n-2)*b^2+...+col(n,r)*a^(n-r)*b^r+...+b^n$$
$$"where "col(n,r)="nCr"=(n!)/(r!(n-r)!)$$
and $n$ is a positive whole number
$$(1+x)^n=1+nx+(n(n-1))/(2!)*x^2+...+(n(n-1)...(n-r+1))/(r!)*x^r+...$$
for $|x|<1$, $n$ real
[Binomial Expansion](open:binomial)

## Differentiation
| $f(x)$ | $f'(x)$ |
|---|---|
| $tan(kx)$ | $k*sec^2(kx)$ |
| $sec(x)$ | $sec(x)*tan(x)$ |
| $cot(x)$ | $-cosec^2(x)$ |
| $cosec(x)$ | $-cosec(x)*cot(x)$ |
Quotient rule $y=u/v$:
$$dy/dx=(v*du/dx-u*dv/dx)/v^2$$

## Differentiation from first principles
$$f'(x)=lim(h→0,(f(x+h)-f(x))/h)$$

## Integration
$$∫(f'(x))/(f(x))*dx=ln|f(x)|+c$$
$$∫f'(x)(f(x))^n*dx=1/(n+1)*(f(x))^(n+1)+c$$
$$∫u*dv/dx*dx=uv-∫v*du/dx*dx$$
[By Parts](open:parts)

## Small angle approximations
$$sin(θ)≈θ$$
$$cos(θ)≈1-θ^2/2$$
$$tan(θ)≈θ$$
where $θ$ is measured in radians

## Trigonometric identities
$$sin(A±B)=sin(A)*cos(B)±cos(A)*sin(B)$$
$$cos(A±B)=cos(A)*cos(B)∓sin(A)*sin(B)$$
$$tan(A±B)=(tan(A)±tan(B))/(1∓tan(A)*tan(B))$$
$$"for "A±B≠(k+1/2)*π$$
[Trig Equation](open:trig)

## Numerical methods
The trapezium rule:
$$∫_a^b y*dx≈1/2*h"{"(y_0+y_n)+2(y_1+y_2+...+y_(n-1))"}"$$
$$"where "h=(b-a)/n$$
[Trapezium Rule](open:trapezium)
The Newton-Raphson iteration for solving $f(x)=0$:
$$x_(n+1)=x_n-f(x_n)/(f'(x_n))$$
[Newton-Raphson](open:newton)

## Probability
$$P(A∪B)=P(A)+P(B)-P(A∩B)$$
$$P(A∩B)=P(A)P(B|A)=P(B)P(A|B)$$
$$P(A|B)=(P(A∩B))/(P(B))$$
[Two Events A, B](open:events)

@ ocr
## Standard deviation
$$√((∑(x-x̄)^2)/n)=√((∑x^2)/n-x̄^2)$$
$$√((∑f(x-x̄)^2)/(∑f))=√((∑fx^2)/(∑f)-x̄^2)$$

@ mei
## Sample variance
$$s^2=S_(xx)/(n-1)$$
$$S_(xx)=∑(x-x̄)^2=∑x^2-((∑x)^2)/n=∑x^2-nx̄^2$$
$$"Standard deviation, "s=√("variance")$$

@ all
## The binomial distribution
If $X"~"B(n,p)$:
@ ocr
$$P(X=x)=col(n,x)*p^x*(1-p)^(n-x)$$
Mean $np$, variance $np(1-p)$
@ mei
$$P(X=r)=col(n,r)*p^r*q^(n-r)$$
where $q=1-p$
Mean of $X$ is $np$
@ all
[Binomial Distribution](open:bdist)

## Test for the mean of a Normal
If $X"~"N(μ,σ^2)$ then
$$x̄"~"N(μ,σ^2/n)$$
$$(x̄-μ)/(σ/√(n))*"~"*N(0,1)$$
[Normal Test: Mean](open:ntest)

## Normal percentage points
@ ocr
$Z"~"N(0,1)$: the $z$ with $P(Z≤z)=p$
| $p$ | $z$ |
|---|---|
| 0.75 | 0.674 |
| 0.90 | 1.282 |
| 0.95 | 1.645 |
| 0.975 | 1.960 |
| 0.99 | 2.326 |
| 0.995 | 2.576 |
| 0.9975 | 2.807 |
| 0.999 | 3.090 |
| 0.9995 | 3.291 |
@ mei
Two tails together $p$%, each $1/2*p$%:
$$P(|Z|>z)=p"%"$$
| $p$ | $z$ |
|---|---|
| 10 | 1.645 |
| 5 | 1.960 |
| 2 | 2.326 |
| 1 | 2.576 |
@ all
[Normal Distribution](open:normal)

## Kinematics
Motion in a straight line:
$$v=u+at$$
$$s=ut+1/2*at^2$$
$$s=1/2*(u+v)t$$
$$v^2=u^2+2as$$
$$s=vt-1/2*at^2$$
Motion in two dimensions, with vectors:
$$vec(v)=vec(u)+vec(a)*t$$
$$vec(s)=vec(u)*t+1/2*vec(a)*t^2$$
$$vec(s)=1/2*(vec(u)+vec(v))t$$
$$vec(s)=vec(v)*t-1/2*vec(a)*t^2$$
[Constant Acceleration](open:suvat)
