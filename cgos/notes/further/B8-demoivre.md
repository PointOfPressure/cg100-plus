ref: aqa B8, edexcel 2.8, ocr 4.02q, mei Pj13
group: Complex Numbers
find: mei Pj12
find: de moivre's theorem demoivre powers of complex numbers multiple angle formula cos 4 theta sin 5 theta tan 3 theta in terms of powers express
find: express cos^4 theta in terms of multiple angles, show that sin 5 theta =, integrate sin^5, hence solve

# De Moivre's Theorem

To raise to a power, raise the **modulus** to the power and **multiply** the argument.
$$(r(cosθ+i*sinθ))^n=r^n*(cos(nθ)+i*sin(nθ))$$ given
For every integer n.

## Prove it
find: prove de Moivre's theorem by induction

For n = 1, 2, 3, … with modulus 1:
1. n = 1: both sides are $cosθ+i*sinθ$. True.
2. Assume $(cosθ+i*sinθ)^k=cos(kθ)+i*sin(kθ)$
3. Multiply by $cosθ+i*sinθ$. Real part:
$$cos(kθ)cosθ-sin(kθ)sinθ=cos((k+1)θ)$$
4. Imaginary part:
$$sin(kθ)cosθ+cos(kθ)sinθ=sin((k+1)θ)$$
5. Conclude.

## A power
find: find (1+i)^10, evaluate power of complex number

Find $(1+√3*i)^5$
1. Modulus 2, argument $π/3$
2. Power 5:
$$2^5*(cos(5π/3)+i*sin(5π/3))$$
$$=32(1/2-√3/2*i)$$
**$$=16-16√3*i$$**

## cos nθ or sin nθ in powers
find: multiple angle formula, show that cos 4 theta = 8cos^4 theta - 8 cos^2 theta + 1

Expand $(c+is)^n$ with the binomial, then take the **real** part for cos, the **imaginary** part for sin, with $c=cosθ$ and $s=sinθ$.
1. Expand:
$$(c+is)^4=c^4+4c^3*(is)+6c^2*(is)^2+4c(is)^3+(is)^4$$
2. Powers of i: i² = −1, i³ = −i, i⁴ = 1
3. Real part: $cos(4θ)=c^4-6c^2*s^2+s^4$
4. Use $s^2=1-c^2$: **$cos(4θ)=8c^4-8c^2+1$**
5. Imaginary part: **$sin(4θ)=4c^3*s-4c*s^3$**
+ Write "comparing real parts". It is a mark.

## tan nθ
find: tan 3 theta in terms of tan theta, divide by cos cubed

Find sin nθ and cos nθ, divide, then divide top and bottom by $c^n$. With t = tan θ:
$$tan(3θ)=(3t-t^3)/(1-3t^2)$$
The equation tan 3θ = 1 then solves the cubic $t^3-3t^2-3t+1=0$: $t=tan(π/12)$, $tan(5π/12)$, $tan(9π/12)$

## Powers in multiple angles
find: express sin^3 theta in terms of sin 3 theta, express cos^4 theta in the form a cos 4 theta + b cos 2 theta + c, integrate powers of cos

With $z=cosθ+i*sinθ$:

| | equals |
|---|---|
| $z+1/z$ | $2cosθ$ |
| $z-1/z$ | $2i*sinθ$ |
| $z^n+1/z^n$ | $2cos(nθ)$ |
| $z^n-1/z^n$ | $2i*sin(nθ)$ |

Write $cos(θ)^4$ in multiple angles.
1. Expand the fourth power:
$$(2cosθ)^4=(z+1/z)^4$$
$$=z^4+4z^2+6+4/z^2+1/z^4$$
2. Pair them:
$$=2cos(4θ)+4×2cos(2θ)+6$$
3. Divide by 2⁴ = 16:
**$$cos(θ)^4=(cos(4θ)+4cos(2θ)+3)/8$$**
+ This is how to integrate $cos(θ)^4$ or $sin(θ)^5$.
! Forgetting i in 2i sin θ. $(2i*sinθ)^3=-8i*sin(θ)^3$

## Go on
[Work one out: cos nθ, sin nθ](solve:Further: de Moivre, sin 5θ)
[Sums of series, C + iS](note:B8b)
[nth roots](note:B10)
