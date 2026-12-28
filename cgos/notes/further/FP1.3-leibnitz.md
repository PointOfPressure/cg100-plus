ref: edexcel FP1 2.3
boards: edexcel
group: FP1: Trigonometry, Calculus
option: edexcel FP1
find: Leibnitz's theorem Leibniz nth derivative of a product d^n y/dx^n binomial coefficients leibnitz
find: use Leibnitz's theorem to find the nth derivative, show that (1-x^2)y_(n+2) - (2n+1)xy_(n+1) - n^2 y_n = 0

# Leibnitz's Theorem

The nth derivative of a product, with the numbers of the binomial theorem:
$$(uv)_n=u*v_n+n*u_1*v_(n-1)+(n(n-1))/2*u_2*v_(n-2)+...+u_n*v$$
$u_r$ means: differentiated r times. The coefficients are ⁿCᵣ.

## Method
1. Take the factor that **dies** (x, x², …) as u: only a few terms are left.
2. Write v, $v_n$, $v_(n-1)$ …
3. Put them in, take out the common factor.

| v | nth derivative |
|---|---|
| $e^(ax)$ | $a^n*e^(ax)$ |
| $sin(ax)$ | $a^n*sin(ax+1/2*nπ)$ |
| $cos(ax)$ | $a^n*cos(ax+1/2*nπ)$ |

## Worked example
$y=x^2*e^(3x)$. Take $u=x^2$: $u_1=2x$, $u_2=2$, then 0.
1. Three terms are left (in the third, $1/2$ × 2 = 1):
$$y_n=3^n*x^2*e^(3x)+n×2x×3^(n-1)*e^(3x)+n(n-1)×3^(n-2)*e^(3x)$$
2. Take out $3^(n-2)*e^(3x)$:
**$$y_n=3^(n-2)*e^(3x)*(9x^2+6nx+n(n-1))$$**
+ Test with n = 1: $3^(-1)*e^(3x)*(9x^2+6x)=e^(3x)*(3x^2+2x)$. Right.

## On an equation
find: differentiate the equation n times, recurrence between derivatives, maclaurin

$(1-x^2)*y''-x*y'=0$, as for y = arcsin x. n times:
1. First product, u is $1-x^2$:
$$(1-x^2)*y_(n+2)-2nx*y_(n+1)-n(n-1)*y_n$$
2. Second product, u is x: $-x*y_(n+1)-n*y_n$
3. Together:
**$$(1-x^2)*y_(n+2)-(2n+1)*x*y_(n+1)-n^2*y_n=0$$**
4. At x = 0: $y_(n+2)=n^2*y_n$, which gives the Maclaurin series.
- $y''$ is already differentiated twice: n more times is $y_(n+2)$.

## Go on
[Work one out](solve:Further: Leibnitz's Theorem)
[Series for equations](note:FP1 3.1)
