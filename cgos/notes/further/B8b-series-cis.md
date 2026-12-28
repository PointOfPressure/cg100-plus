ref: aqa B8b, edexcel 2.8b, ocr 4.02q2, mei Pj13b
group: Complex Numbers
find: sum of series C+iS cos theta + cos 2 theta + cos 3 theta geometric series complex infinite sum of cosines sines
find: by considering C + iS show that, sums of series using de moivre, find the sum of the series

# Series: C + iS

A sum of cosines C and the matching sum of sines S make **C + iS**, a geometric or binomial series in $e^(iθ)$. Sum it, then take the real or imaginary part.

## Method
1. Write S with the same coefficients as C (or the other way round).
2. C + iS: each $cos(nθ)+i*sin(nθ)$ is $e^(niθ)$
3. Sum the geometric series, or spot $(1+e^(iθ))^n$
4. Make the bottom real (below).
5. Real part is C, imaginary part is S.

## Making the bottom real
find: multiply by conjugate e^-i theta, 1 + e^i theta = 2cos(theta/2)

| Bottom | Do |
|---|---|
| $1-a*e^(iθ)$ | $"times "1-a*e^(-iθ)" is "1-2a*cosθ+a^2$ |
| $e^(iθ)-1$ | $=2i*sin(θ/2)*e^(iθ/2)$ |
| $e^(iθ)+1$ | $=2cos(θ/2)*e^(iθ/2)$ |

## Worked example
Find C, a sum for ever:
$$C=1+1/2*cosθ+1/4*cos(2θ)+...$$
1. $C+iS=1+1/2*e^(iθ)+1/4*e^(2iθ)+...$
2. Geometric, first term 1, ratio $1/2*e^(iθ)$. Its modulus is $1/2$, less than 1, so it converges.
3. Sum to infinity:
$$C+iS=1/(1-1/2*e^(iθ))=2/(2-e^(iθ))$$
4. Top and bottom × $(2-e^(-iθ))$. Bottom: $4-4cosθ+1$
5. Top: $4-2cosθ+2i*sinθ$
6. The real part is C:
**$$C=(4-2cosθ)/(5-4cosθ)$$**
7. The imaginary part is S:
$$S=(2sinθ)/(5-4cosθ)$$
+ Say why it converges: the modulus of the ratio is less than 1.

## Go on
[Work one out](solve:Further: Series C+iS)
[De Moivre](note:B8)
