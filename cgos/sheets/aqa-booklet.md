<!-- AQA 7356/7357 formulae booklet v2.0, pages 4-6 -->
## Binomial expansion
$$(a+b)^n=a^n+col(n,1)*a^(n-1)*b+col(n,2)*a^(n-2)*b^2+...+col(n,r)*a^(n-r)*b^r+...+b^n$$
for $n=1$, 2, 3, …
$$col(n,r)="nCr"=(n!)/(r!(n-r)!)$$
$$(1+x)^n=1+nx+(n(n-1))/(2!)*x^2+...+(n(n-1)...(n-r+1))/(r!)*x^r+...$$
for $|x|<1$, $n$ rational
[Binomial Expansion](open:binomial)

## Arithmetic series
$$S_n=1/2*n(a+l)=1/2*n(2a+(n-1)d)$$
[Arithmetic Series](open:arithmetic)

## Geometric series
$$S_n=(a(1-r^n))/(1-r)$$
$$S_∞=a/(1-r)$$
for $|r|<1$
[Geometric Series](open:geometric)

## Trigonometry: small angles
For small angle $θ$, measured in radians:
$$sin(θ)≈θ$$
$$cos(θ)≈1-θ^2/2$$
$$tan(θ)≈θ$$

## Trigonometric identities
$$sin(A±B)=sin(A)*cos(B)±cos(A)*sin(B)$$
$$cos(A±B)=cos(A)*cos(B)∓sin(A)*sin(B)$$
$$tan(A±B)=(tan(A)±tan(B))/(1∓tan(A)*tan(B))$$
$$"for "A±B≠(k+1/2)*π$$
[Trig Equation](open:trig)

## Differentiation
| $f(x)$ | $f'(x)$ |
|---|---|
| $tan(x)$ | $sec^2(x)$ |
| $cosec(x)$ | $-cosec(x)*cot(x)$ |
| $sec(x)$ | $sec(x)*tan(x)$ |
| $cot(x)$ | $-cosec^2(x)$ |
| $f(x)/g(x)$ | $(f'(x)g(x)-f(x)g'(x))/((g(x))^2)$ |

## Differentiation from first principles
$$f'(x)=lim(h→0,(f(x+h)-f(x))/h)$$

## Integration
$$∫u*dv/dx*dx=uv-∫v*du/dx*dx$$
[By Parts](open:parts)
$$∫(f'(x))/(f(x))*dx=ln|f(x)|+c$$
| $f(x)$ | $∫f(x)*dx$ |
|---|---|
| $tan(x)$ | $ln\|sec(x)\|+c$ |
| $cot(x)$ | $ln\|sin(x)\|+c$ |

## Numerical solution of equations
Newton-Raphson, for solving $f(x)=0$:
$$x_(n+1)=x_n-f(x_n)/(f'(x_n))$$
[Newton-Raphson](open:newton)

## Numerical integration
The trapezium rule:
$$∫_a^b y*dx≈1/2*h((y_0+y_n)+2(y_1+y_2+...+y_(n-1)))$$
$$"where "h=(b-a)/n$$
[Trapezium Rule](open:trapezium)

## Mechanics: constant acceleration
$$s=ut+1/2*at^2$$
$$s=vt-1/2*at^2$$
$$v=u+at$$
$$s=1/2*(u+v)t$$
$$v^2=u^2+2as$$
The first four hold for vectors too
[Constant Acceleration](open:suvat)

## Probability
$$P(A∪B)=P(A)+P(B)-P(A∩B)$$
$$P(A∩B)=P(A)×P(B|A)$$
[Two Events A, B](open:events)

## Standard deviation
$$√((∑(x-x̄)^2)/n)=√((∑x^2)/n-x̄^2)$$

## Discrete distributions
Binomial $B(n,p)$:
$$P(X=x)=col(n,x)*p^x*(1-p)^(n-x)$$
Mean $np$, variance $np(1-p)$
[Binomial Distribution](open:bdist)

## Sampling distributions
For a random sample of $n$ observations from $N(μ,σ^2)$:
$$(x̄-μ)/(σ/√(n))*"~"*N(0,1)$$
[Normal Test: Mean](open:ntest)
