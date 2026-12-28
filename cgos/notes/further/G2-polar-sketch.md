ref: aqa G2, edexcel 7.2, ocr 4.09b, mei Pp2
group: Polar Coordinates
find: sketch polar curve cardioid rose petals spiral lemniscate loop tangent at the pole symmetry polar graph
find: sketch the curve with polar equation r = a(1 + cos theta), find the tangents at the pole

# Polar Curves

Make a table of r for θ = 0, $π/6$, $π/4$, $π/3$, $π/2$ … and look for **symmetry**: only cos θ in it, the curve is symmetrical in the initial line; only sin θ, in the line $θ=π/2$.

## The shapes to know
```fig 140
view 60 4 300 136 -4 4 -2.2 2.2
axes
step 1
curve 2.8 0 2.76 0.36 2.66 0.71 2.49 1.03 2.26 1.31 1.99 1.53 1.69 1.69 1.37 1.79 1.05 1.82 0.74 1.79 0.46 1.7 0.21 1.57 0 1.4 -0.16 1.21 -0.27 1 -0.33 0.8 -0.35 0.61 blue thick
curve -0.35 0.61 -0.33 0.43 -0.29 0.29 -0.23 0.18 -0.16 0.09 -0.1 0.04 -0.05 0.01 -0.01 0 0 0 -0.01 0 -0.05 -0.01 -0.1 -0.04 -0.16 -0.09 -0.23 -0.18 -0.29 -0.29 -0.33 -0.43 -0.35 -0.61 blue thick
curve -0.35 -0.61 -0.33 -0.8 -0.27 -1 -0.16 -1.21 0 -1.4 0.21 -1.57 0.46 -1.7 0.74 -1.79 1.05 -1.82 1.37 -1.79 1.69 -1.69 1.99 -1.53 2.26 -1.31 2.49 -1.03 2.66 -0.71 2.76 -0.36 2.8 0 blue thick
cap **Cardioid** r = a(1 + cos θ): 2a to the right, a cusp at the pole
step 2
curve 0 0 0.03 -0.29 0.11 -0.57 0.25 -0.83 0.44 -1.06 0.67 -1.25 0.93 -1.39 1.21 -1.47 1.5 -1.5 1.79 -1.47 2.07 -1.39 2.33 -1.25 2.56 -1.06 2.75 -0.83 2.89 -0.57 2.97 -0.29 3 0 blue thick
curve 3 0 2.97 0.29 2.89 0.57 2.75 0.83 2.56 1.06 2.33 1.25 2.07 1.39 1.79 1.47 1.5 1.5 1.21 1.47 0.93 1.39 0.67 1.25 0.44 1.06 0.25 0.83 0.11 0.57 0.03 0.29 0 0 blue thick
cap **Circle** r = 2a cos θ through the pole, centre (a, 0)
step 3
shape 0 0 0.24 -0.2 0.5 -0.36 0.77 -0.47 1.05 -0.53 1.31 -0.54 1.54 -0.5 1.73 -0.42 1.88 -0.3 1.97 -0.15 2 0 1.97 0.15 1.88 0.3 1.73 0.42 1.54 0.5 1.31 0.54 1.05 0.53 0.77 0.47 0.5 0.36 0.24 0.2 0 0 blue thick
shape 0 0 -0.24 0.2 -0.5 0.36 -0.77 0.47 -1.05 0.53 -1.31 0.54 -1.54 0.5 -1.73 0.42 -1.88 0.3 -1.97 0.15 -2 0 -1.97 -0.15 -1.88 -0.3 -1.73 -0.42 -1.54 -0.5 -1.31 -0.54 -1.05 -0.53 -0.77 -0.47 -0.5 -0.36 -0.24 -0.2 0 0 blue thick
shape 0 0 -0.2 -0.24 -0.36 -0.5 -0.47 -0.77 -0.53 -1.05 -0.54 -1.31 -0.5 -1.54 -0.42 -1.73 -0.3 -1.88 -0.15 -1.97 0 -2 0.15 -1.97 0.3 -1.88 0.42 -1.73 0.5 -1.54 0.54 -1.31 0.53 -1.05 0.47 -0.77 0.36 -0.5 0.2 -0.24 0 0 red dash
shape 0 0 0.2 0.24 0.36 0.5 0.47 0.77 0.53 1.05 0.54 1.31 0.5 1.54 0.42 1.73 0.3 1.88 0.15 1.97 0 2 -0.15 1.97 -0.3 1.88 -0.42 1.73 -0.5 1.54 -0.54 1.31 -0.53 1.05 -0.47 0.77 -0.36 0.5 -0.2 0.24 0 0 red dash
cap r = a cos 2θ: two petals where r ≥ 0; the other two (dashed) come from r < 0
step 4
curve 0 0 0.06 0.01 0.12 0.05 0.16 0.11 0.18 0.18 0.18 0.27 0.15 0.36 0.09 0.44 0 0.52 -0.11 0.57 -0.25 0.6 -0.4 0.59 -0.55 0.55 -0.7 0.47 -0.84 0.35 -0.95 0.19 -1.04 0 blue thick
curve -1.04 0 -1.08 -0.21 -1.08 -0.45 -1.02 -0.68 -0.92 -0.92 -0.76 -1.13 -0.55 -1.32 -0.29 -1.46 0 -1.56 0.32 -1.59 0.64 -1.56 0.97 -1.45 1.28 -1.28 1.56 -1.04 1.8 -0.74 1.97 -0.39 2.07 0 blue thick
cap **Spiral** r = kθ
step 5
curve 2.75 0 2.72 0.36 2.62 0.7 2.46 1.02 2.25 1.3 2 1.54 1.72 1.72 1.41 1.84 1.1 1.91 0.79 1.91 0.5 1.87 0.23 1.78 0 1.65 -0.2 1.49 -0.35 1.32 -0.47 1.14 -0.55 0.95 blue thick
curve -0.55 0.95 -0.6 0.78 -0.62 0.62 -0.62 0.47 -0.6 0.35 -0.59 0.24 -0.57 0.15 -0.55 0.07 -0.55 0 -0.55 -0.07 -0.57 -0.15 -0.59 -0.24 -0.6 -0.35 -0.62 -0.47 -0.62 -0.62 -0.6 -0.78 -0.55 -0.95 blue thick
curve -0.55 -0.95 -0.47 -1.14 -0.35 -1.32 -0.2 -1.49 0 -1.65 0.23 -1.78 0.5 -1.87 0.79 -1.91 1.1 -1.91 1.41 -1.84 1.72 -1.72 2 -1.54 2.25 -1.3 2.46 -1.02 2.62 -0.7 2.72 -0.36 2.75 0 blue thick
cap r = a(3 + 2 cos θ): never reaches the pole, a dent on the left
step 6
curve 0 0 0.7 -0.63 1.02 -0.84 1.3 -0.96 1.54 -1.03 1.77 -1.06 1.97 -1.05 2.16 -1.02 2.33 -0.97 2.48 -0.89 2.62 -0.79 2.73 -0.68 2.83 -0.56 2.9 -0.43 2.96 -0.29 2.99 -0.15 3 0 blue thick
curve 3 0 2.99 0.15 2.96 0.29 2.9 0.43 2.83 0.56 2.73 0.68 2.62 0.79 2.48 0.89 2.33 0.97 2.16 1.02 1.97 1.05 1.77 1.06 1.54 1.03 1.3 0.96 1.02 0.84 0.7 0.63 0 0 blue thick
curve 0 0 -0.7 0.63 -1.02 0.84 -1.3 0.96 -1.54 1.03 -1.77 1.06 -1.97 1.05 -2.16 1.02 -2.33 0.97 -2.48 0.89 -2.62 0.79 -2.73 0.68 -2.83 0.56 -2.9 0.43 -2.96 0.29 -2.99 0.15 -3 0 blue thick
curve -3 0 -2.99 -0.15 -2.96 -0.29 -2.9 -0.43 -2.83 -0.56 -2.73 -0.68 -2.62 -0.79 -2.48 -0.89 -2.33 -0.97 -2.16 -1.02 -1.97 -1.05 -1.77 -1.06 -1.54 -1.03 -1.3 -0.96 -1.02 -0.84 -0.7 -0.63 0 0 blue thick
cap r² = a² cos 2θ: two loops, only where cos 2θ ≥ 0
```
| Equation | Curve |
|---|---|
| r = a | circle, centre the pole |
| θ = α | **half**-line from the pole |
| $r=a*sec(θ)$ | the line x = a |
| $r=p*sec(α-θ)$ | a line, distance p from the pole |

## r = p + q cos θ
find: loop, dimple, limacon

| p and q (> 0) | Shape |
|---|---|
| p ≥ 2q | an egg |
| q < p < 2q | with a dent |
| p = q | cardioid |
| p < q | r is negative for some θ |

## At the pole
find: tangents at the pole

Solve **r = 0**: those half-lines θ = … are the tangents at the pole. $r=a*cos(2θ)$: $θ=±π/4$ and $θ=±(3π)/4$.

## Negative r
find: r negative, broken line

A point with r < 0 is on the **other side** of the pole.
@ ocr
OCR takes **r ≥ 0**: leave those parts out.
@ mei
MEI draws the parts with r < 0 as a **broken line**.
@ aqa edexcel
Look at what the question says about r, often "r ≥ 0" or the range of θ.
@ all

## On the sketch
+ Label the pole, the initial line, and the distances where it crosses the axes: (2a, 0), $(a,π/2)$.
+ The right behaviour at the pole: a cusp or a smooth loop.

@ edexcel
## Tangents to the curve
find: tangent parallel to the initial line, tangent perpendicular to the initial line

| Tangent | Solve |
|---|---|
| parallel to the initial line | $d/dθ*(r*sin(θ))=0$ |
| perpendicular to it | $d/dθ*(r*cos(θ))=0$ |

$r=a(1+cos(θ))$, parallel:
1. $r*sin(θ)=a(sin(θ)+1/2*sin(2θ))$
2. Differentiate: $cos(θ)+cos(2θ)=0$
3. $2cos^2(θ)+cos(θ)-1=0$
4. $cos(θ)=1/2$ (or −1, the pole)
5. Points **$((3a)/2,±π/3)$**
@ all

## Go on
[Work one out](solve:Further: Polar Curve)
[Areas](note:G3)
[Conversion](note:G1)
