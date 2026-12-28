ref: aqa B9, edexcel 2.9, ocr 4.02d, mei Pj14
group: Complex Numbers
find: ocr 4.02n
find: exponential form re^i theta euler's formula e^i pi = -1 euler relation cos theta sin theta in terms of e exponential
find: write in the form r e^(i theta), express in exponential form, show that cos theta = half e^i theta + e^-i theta

# Exponential Form

$$e^(iθ)=cosθ+i*sinθ$$ learn
So **$z=r(cosθ+i*sinθ)=r*e^(iθ)$**, with $r=|z|$ and $θ=arg(z)$ in radians.

## Rules
find: multiply complex numbers in exponential form, conjugate of re^i theta

The laws of indices do the work: multiply r's, add θ's.

| | |
|---|---|
| product | $r_1*r_2*e^(i(θ_1+θ_2))$ |
| quotient | $r_1/r_2*e^(i(θ_1-θ_2))$ |
| conjugate | $r*e^(-iθ)$ |
| nth power | $r^n*e^(niθ)$ |
| the same number | $r*e^(i(θ+2πk))$ |

## cos and sin from e
$$cosθ=(e^(iθ)+e^(-iθ))/2$$ learn
$$sinθ=(e^(iθ)-e^(-iθ))/(2i)$$ learn
**Proof:** $e^(-iθ)=cosθ-i*sinθ$. Add it to $e^(iθ)$ for 2 cos θ, subtract it for 2i sin θ.

## Worked example
Find $(1-i)^10$
1. $r=√2$ and $θ=-π/4$ (bottom right)
2. Power 10:
$$(√2)^10*e^(-10πi/4)=32e^(-5πi/2)$$
3. Add 2π to the argument: $-5π/2+2π=-π/2$
**$$32e^(-iπ/2)=-32i$$**
! Degrees. θ must be in radians.
! r negative: r is a modulus, so −2 is $2e^(iπ)$, not $-2e^0$.

## Go on
[Work one out](solve:Further: Complex Numbers)
[De Moivre](note:B8)
