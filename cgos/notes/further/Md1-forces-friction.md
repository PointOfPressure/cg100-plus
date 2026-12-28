ref: mei Md1
boards: mei
group: Mechanics: Forces
option: mei Mechanics
find: friction coefficient of friction normal reaction contact force resolve forces resultant equilibrium of a particle triangle of forces rough slope inclined plane mei Md2 Md3 Md4 Md5 Md6 Md7 Md8 Md9 Md10
find: find the coefficient of friction, show that the block slides, find the magnitude and direction of the resultant, find the tension in each string

# Forces, Friction

> F ≤ μR. **Sliding, or about to slide: F = μR**
R is the **normal** reaction, F the friction along the surface, against the sliding. Together they are the total **contact force**. Smooth: F = 0.
! F = μR for a block at rest that isn't about to slide. Then F is just what balances.

## Method
1. Draw **all** forces: weight, normal reaction, friction, tensions, pushes.
2. Resolve in two directions at right angles: on a slope **along** it and **across** it.
3. At rest: each sum = 0. Moving: along the motion = ma.
4. R first, then friction.

## On a slope
find: rough inclined plane, slides down, limiting equilibrium tan alpha = mu

```fig 118
line 20 106 240 106 thick
line 20 106 232 28 thick
arrow 126 60 126 108 red thick
arrow 126 60 110 16 blue thick
arrow 126 60 170 44 green thick
dot 126 60 4
text 138 98 "W" red bold
text 98 20 "R" blue bold
text 176 34 "F" green bold
arc 20 106 44 0 20
text 76 97 "α" bold
text 250 30 "along: W sin α" red l
text 250 50 "across: W cos α" red l
text 250 74 "R = W cos α" blue l
text 250 94 "F up the slope" green l
```
4 kg, α = 25°, μ = 0.3:
1. R = 39.2 cos 25° = 35.5 N, so friction at most 0.3R = 10.7 N
2. Down the slope: 39.2 sin 25° = 16.6 N > 10.7: it **slides**
3. 16.57 − 10.66 = 4a: a = **1.48 m s⁻²**
**About to slide** under its weight alone: $W*sin(α)=μ*W*cos(α)$. Divide by W cos α: **tan α = μ**, whatever the mass.

## A pull at an angle
find: force at an angle to the horizontal reduces the reaction

10 kg on rough ground, μ = 0.4, pulled with 50 N at 30° above the horizontal:
1. Up: R + 50 sin 30° = 98, R = **73 N**
2. Friction at most 29.2 N; along: 50 cos 30° = 43.3 N: it moves
3. 43.3 − 29.2 = 10a: a = **1.41 m s⁻²**
! R = mg. The pull lifts, so R is smaller.

## Resultant
find: resultant of several forces components bearing

Add the parts: X = sum of F cos θ, Y = sum of F sin θ. Size $√(X^2+Y^2)$, direction $tan(θ)=Y/X$: draw it to see the quadrant.

## Equilibrium of a particle
find: triangle of forces, polygon of forces closed

Forces drawn head to tail make a **closed** figure. Three forces: a triangle, use the sine or cosine rule.
20 N lamp on two strings at 30° and 60° to the horizontal: the strings are at right angles, so the triangle is too:
1. The 30° string: T₁ = 20 cos 60° = **10 N**
2. The 60° string: T₂ = 20 cos 30° = **17.3 N**

## Go on
[Forces at a point](solve:Further: Forces at a Point)
[Blocks and strings](solve:Further: Blocks, String and Pulley)
[Moments, toppling](note:ME5)
[In words](solve:Further: Explain, Mechanics)
