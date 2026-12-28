ref: edexcel FP1 1.1
boards: edexcel
group: FP1: Trigonometry, Calculus
option: edexcel FP1
find: t formulae t = tan(theta/2) half angle tangent weierstrass substitution identities equations a cos x + b sin x = c edexcel FP1 1.2 1.3 2.5 universal substitution
find: use the substitution t = tan(x/2), show that using the t-formulae, find the exact value of the integral

# t-Formulae

With **$t=tan(θ/2)$**:
$$sin(θ)=(2t)/(1+t^2)$$ learn
$$cos(θ)=(1-t^2)/(1+t^2)$$ learn
$$tan(θ)=(2t)/(1-t^2)$$ learn
**Why:** tan θ is the double-angle formula. A right-angled triangle with sides 2t and $1-t^2$ has the hypotenuse $1+t^2$.

## Prove an identity
find: prove trig identity with t

Put t in, make one fraction, cancel.
$$(1-cosθ)/sinθ=(1+t^2-(1-t^2))/(2t)$$
$$=(2t^2)/(2t)=t$$
**$$=tan(θ/2)$$**

## Solve an equation
find: solve a cos x + b sin x = c

$2cos(x)+3sin(x)=3$, 0 ≤ x < 2π
1. Put t in, multiply by $1+t^2$:
$$2(1-t^2)+6t=3(1+t^2)$$
2. $5t^2-6t+1=0$, so $(5t-1)(t-1)=0$
3. t = 1 or t = 0.2, with $x/2$ from 0 to π
4. $x=2tan^(-1)(1)$ = **$π/2$**
5. Or $x=2tan^(-1)(0.2)$ = **0.395**
- t doesn't exist at **x = π**. Test x = π in the first equation by itself. Here: −2 ≠ 3, so it isn't a solution.
+ If the t² disappear, x = π **is** a solution.

## Integrate
find: Weierstrass substitution integral 1/(a + b cos x)

$$dx=2/(1+t^2)*dt$$ learn
$$∫_0^(π/2) 1/(5+4cos(x))*dx$$
1. The bottom:
$$5+4cos(x)=(9+t^2)/(1+t^2)$$
2. Limits: t from 0 to **1**
3. Put it all in, $1+t^2$ cancels:
$$=∫_0^1 2/(9+t^2)*dt$$
$$=[2/3*"arctan"(t/3)]_0^1$$
**$$=2/3*"arctan"(1/3)=0.215$$**

In the same way:
$$∫"cosec"(x)*dx=∫1/t*dt=ln(abs(tan(x/2)))+c$$
! Old limits with the new variable.

## Go on
[Work one out](solve:Further: t=tan(x/2) Substitution)
[Inverse trig integrals](note:E5)
