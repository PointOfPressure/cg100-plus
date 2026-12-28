ref: aqa G3, edexcel 7.3, ocr 4.09c, mei Pp3
group: Polar Coordinates
find: area enclosed by a polar curve area between two polar curves one half integral r squared
find: find the exact area of the region bounded by the curve and the half-lines, find the area inside both curves

# Polar Area

$$A=1/2*∫r^2*dθ$$ given
The limits are the two **angles** (radians) that the region lies between.

## Worked example
find: area of a cardioid

$r=1+cos(θ)$, the whole curve
1. Symmetry: twice the part from 0 to π
$$A=2×1/2*∫_0^π (1+cos(θ))^2*dθ$$
2. Square:
$$=∫_0^π (1+2cos(θ)+cos^2(θ))*dθ$$
3. $cos^2(θ)=1/2*(1+cos(2θ))$:
$$=[(3θ)/2+2sin(θ)+1/4*sin(2θ)]_0^π$$
**$$=(3π)/2$$**
- Squaring wrong: $(1+cos(θ))^2$ has the middle term 2 cos θ.
! Forgetting ½.

## One loop
Limits: two neighbouring solutions of r = 0. One petal of $r=a*cos(2θ)$: $-π/4$ to $π/4$.
$$A=1/2*a^2*∫_(-π/4)^(π/4) cos^2(2θ)*dθ$$
**$$=(πa^2)/8$$**

## Two curves
find: area common to both curves, inside one and outside the other

r = 1 + cos θ (blue) and r = 3 cos θ (red)
```fig 150
view 60 4 304 148 -1 3.88 -1.44 1.44
axes
curve 2 0 1.97 0.26 1.9 0.51 1.78 0.74 1.62 0.93 1.42 1.09 1.21 1.21 0.98 1.28 0.75 1.3 0.53 1.28 0.33 1.22 0.15 1.12 0 1 -0.11 0.86 -0.19 0.72 -0.24 0.57 -0.25 0.43 blue thick
curve -0.25 0.43 -0.24 0.31 -0.21 0.21 -0.16 0.13 -0.12 0.07 -0.07 0.03 -0.03 0.01 -0.01 0 0 0 -0.01 0 -0.03 -0.01 -0.07 -0.03 -0.12 -0.07 -0.16 -0.13 -0.21 -0.21 -0.24 -0.31 -0.25 -0.43 blue thick
curve -0.25 -0.43 -0.24 -0.57 -0.19 -0.72 -0.11 -0.86 0 -1 0.15 -1.12 0.33 -1.22 0.53 -1.28 0.75 -1.3 0.98 -1.28 1.21 -1.21 1.42 -1.09 1.62 -0.93 1.78 -0.74 1.9 -0.51 1.97 -0.26 2 0 blue thick
curve 0 0 0.03 -0.29 0.11 -0.57 0.25 -0.83 0.44 -1.06 0.67 -1.25 0.93 -1.39 1.21 -1.47 1.5 -1.5 1.79 -1.47 2.07 -1.39 2.33 -1.25 2.56 -1.06 2.75 -0.83 2.89 -0.57 2.97 -0.29 3 0 red thick
curve 3 0 2.97 0.29 2.89 0.57 2.75 0.83 2.56 1.06 2.33 1.25 2.07 1.39 1.79 1.47 1.5 1.5 1.21 1.47 0.93 1.39 0.67 1.25 0.44 1.06 0.25 0.83 0.11 0.57 0.03 0.29 0 0 red thick
line 0 0 0.75 1.3 grey dash
line 0 0 0.75 -1.3 grey dash
dot 0.75 1.3
dot 0.75 -1.3
view
text 252 12 "θ = π/3"
text 252 142 "θ = −π/3"
```
1. They meet where $1+cos(θ)=3cos(θ)$: $cos(θ)=1/2$, $θ=±π/3$
2. **Inside both:** from 0 to $π/3$ the nearer curve is 1 + cos θ, from $π/3$ to $π/2$ it is 3 cos θ. Twice the two pieces:
$$∫_0^(π/3) (1+cos(θ))^2*dθ+∫_(π/3)^(π/2) 9cos^2(θ)*dθ$$
**$$=(5π)/4$$**
3. **Inside red, outside blue:**
$$1/2*∫_(-π/3)^(π/3) (9cos^2(θ)-(1+cos(θ))^2)*dθ$$
**$$=π$$**
+ Draw the line from the pole to where they meet: it shows which curve bounds each piece.
! $(r_1-r_2)^2$ for the area between. It is $r_1^2-r_2^2$.

## Go on
[Work one out](solve:Further: Polar Curve)
[Sketches](note:G2)
