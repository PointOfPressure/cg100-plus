<!-- Pearson Edexcel 9MA0 formulae booklet, Issue 1, July 2017, section 2 (booklet pages 5-8) -->
## Mensuration
$$"Surface area of sphere"=4π*r^2$$
$$"Area of curved surface of cone"=π*r×"slant height"$$

## Arithmetic series
$$S_n=1/2*n(a+l)=1/2*n[2a+(n-1)d]$$
[Arithmetic Series](open:arithmetic)

## Binomial series
$$(a+b)^n=a^n+col(n,1)*a^(n-1)*b+col(n,2)*a^(n-2)*b^2+...+col(n,r)*a^(n-r)*b^r+...+b^n$$
for $n=1$, 2, 3, …
$$"where "col(n,r)="nCr"=(n!)/(r!(n-r)!)$$
$$(1+x)^n=1+nx+(n(n-1))/(1×2)*x^2+...+(n(n-1)...(n-r+1))/(1×2×...×r)*x^r+...$$
for $|x|<1$, $n$ real
[Binomial Expansion](open:binomial)

## Logarithms and exponentials
$$log_a(x)=(log_b(x))/(log_b(a))$$
$$e^(xln(a))=a^x$$

## Geometric series
$$S_n=(a(1-r^n))/(1-r)$$
$$S_∞=a/(1-r)$$
for $|r|<1$
[Geometric Series](open:geometric)

## Trigonometric identities
$$sin(A±B)=sin(A)*cos(B)±cos(A)*sin(B)$$
$$cos(A±B)=cos(A)*cos(B)∓sin(A)*sin(B)$$
$$tan(A±B)=(tan(A)±tan(B))/(1∓tan(A)*tan(B))$$
$$"for "A±B≠(k+1/2)*π$$
[Trig Equation](open:trig)
$$sin(A)+sin(B)=2sin((A+B)/2)*cos((A-B)/2)$$
$$sin(A)-sin(B)=2cos((A+B)/2)*sin((A-B)/2)$$
$$cos(A)+cos(B)=2cos((A+B)/2)*cos((A-B)/2)$$
$$cos(A)-cos(B)=-2sin((A+B)/2)*sin((A-B)/2)$$

## Small angle approximations
$$sin(θ)≈θ$$
$$cos(θ)≈1-θ^2/2$$
$$tan(θ)≈θ$$
where $θ$ is measured in radians

## Differentiation: First Principles
$$f'(x)=lim(h→0,(f(x+h)-f(x))/h)$$

## Differentiation
| $f(x)$ | $f'(x)$ |
|---|---|
| $tan(kx)$ | $k*sec^2(kx)$ |
| $sec(kx)$ | $k*sec(kx)*tan(kx)$ |
| $cot(kx)$ | $-k*cosec^2(kx)$ |
| $cosec(kx)$ | $-k*cosec(kx)*cot(kx)$ |
| $f(x)/g(x)$ | $(f'(x)g(x)-f(x)g'(x))/((g(x))^2)$ |

## Integration (+ constant)
| $f(x)$ | $∫f(x)*dx$ |
|---|---|
| $sec^2(kx)$ | $1/k*tan(kx)$ |
| $tan(kx)$ | $1/k*ln\|sec(kx)\|$ |
| $cot(kx)$ | $1/k*ln\|sin(kx)\|$ |
| $cosec(kx)$ | $-1/k*ln\|cosec(kx)+cot(kx)\|$ |
| or | $1/k*ln\|tan(1/2*kx)\|$ |
| $sec(kx)$ | $1/k*ln\|sec(kx)+tan(kx)\|$ |
| or | $1/k*ln\|tan(1/2*kx+1/4*π)\|$ |
$$∫u*dv/dx*dx=uv-∫v*du/dx*dx$$
[By Parts](open:parts)

## Numerical methods
The trapezium rule:
$$∫_a^b y*dx≈1/2*h"{"(y_0+y_n)+2(y_1+y_2+...+y_(n-1))"}"$$
$$"where "h=(b-a)/n$$
[Trapezium Rule](open:trapezium)
The Newton-Raphson iteration for solving $f(x)=0$:
$$x_(n+1)=x_n-f(x_n)/(f'(x_n))$$
[Newton-Raphson](open:newton)

## Statistics: probability
$$P(A')=1-P(A)$$
$$P(A∪B)=P(A)+P(B)-P(A∩B)$$
$$P(A∩B)=P(A)P(B|A)$$
$$P(A|B)=(P(B|A)P(A))/(P(B|A)P(A)+P(B|A')P(A'))$$
For independent events $A$ and $B$:
$$P(B|A)=P(B)$$
$$P(A|B)=P(A)$$
$$P(A∩B)=P(A)P(B)$$
[Two Events A, B](open:events)

## Statistics: standard deviation
$$"Standard deviation"=√("Variance")$$
$$"Interquartile range"="IQR"=Q_3-Q_1$$
For a set of $n$ values of $x$:
$$S_(xx)=∑(x-x̄)^2=∑x^2-((∑x)^2)/n$$
$$"Standard deviation"=√(S_(xx)/n)" or "√((∑x^2)/n-x̄^2)$$

## Statistics: distributions
Binomial $B(n,p)$:
$$P(X=x)=col(n,x)*p^x*(1-p)^(n-x)$$
Mean $np$, variance $np(1-p)$
[Binomial Distribution](open:bdist)
For a random sample of $n$ observations from $N(μ,σ^2)$:
$$(x̄-μ)/(σ/√(n))*"~"*N(0,1)$$
[Normal Test: Mean](open:ntest)

## Statistical tables
Binomial Cumulative Distribution Function
[Binomial Cumulative](open:table-binomial)
Percentage Points of The Normal Distribution
[Percentage Points](open:table-normal)
Critical Values: Product Moment Coefficient
[Correlation (PMCC)](open:table-pmcc)
[Random Numbers](open:table-random)

## Mechanics: kinematics
Motion in a straight line, constant acceleration:
$$v=u+at$$
$$s=ut+1/2*at^2$$
$$s=vt-1/2*at^2$$
$$v^2=u^2+2as$$
$$s=1/2*(u+v)t$$
[Constant Acceleration](open:suvat)
