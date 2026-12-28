ref: aqa MB2b, edexcel FM1 5.1, ocr 6.03l, mei Mi13
group: Mechanics: Momentum and Collisions, edexcel FM1: Collisions
option: Mechanics, edexcel FM1
find: mei Mi14 Mi15 Mi16 Mi17
find: oblique impact at an angle smooth fixed surface wall components parallel perpendicular edexcel FM1 5.2 line of centres spheres
find: find the speed and direction of the ball after it hits the smooth wall, angle of deflection

# Oblique Impacts

Split the velocity. **Parallel** to a smooth surface nothing changes. **Perpendicular** to it: × e and turned round.
```fig 106
line 20 92 340 92 thick
box 20 93 320 9 "" grey fill:grey
arrow 60 22 170 90 blue thick
arrow 170 90 280 46 red thick
line 170 90 170 10 grey dash
text 62 52 "u" blue bold
text 262 40 "v" red bold
arc 170 92 34 148 180
text 112 80 "α"
arc 170 92 34 0 22
text 214 82 "β"
text 190 12 "along: u cos α = v cos β"
text 190 28 "across: e u sin α = v sin β"
```
> $tan(β)=e*tan(α)$

## Worked example
10 m s⁻¹ at 60° to the wall, $e=1/2$.
1. Along: 10 cos 60° = 5, stays 5
2. Across: 10 sin 60° = 8.66, becomes 4.33
3. Speed $√(5^2+4.33^2)$ = **6.61 m s⁻¹**
4. Angle $tan^(-1)(4.33/5)$ = **40.9°** to the wall
+ Say why the part along the wall stays: "the wall is smooth, so there is no impulse along it".
! Taking the angle with the wall for the angle with the normal. Mark it in the sketch.

**A wall that isn't smooth:** friction gives an impulse **along** the wall too. The part along it gets smaller, the total impulse larger: $√(I^2+J^2)$.

## With vectors
find: collision with a wall vectors i j, wall parallel to i

Wall along i, u = 4i − 6j, $e=1/2$: v = 4i + 3j.
A wall in another direction: use scalar products with a unit vector along it and one across it.

## A corner
Two walls at right angles, both smooth: one bounce changes one part, the next the other part.
@ edexcel ocr mei

## Two spheres
find: oblique impact of two smooth spheres, line of centres

Only the parts **along the line of centres** change. For these use momentum and restitution; the parts across stay.
A, 2 kg, moves with 4i + 3j; B, 1 kg, is at rest; the line of centres is i; $e=1/2$.
1. Momentum along i: 2a + b = 2 × 4 = 8
Restitution: $b-a=1/2×4=2$
2. a = 2, b = 4
3. **A: 2i + 3j. B: 4i**
+ The struck sphere, at rest before, moves off **along the line of centres**.
+ **Angle of deflection:** between the velocity before and after.
@ all

## Assumptions
find: assumptions when modelling an oblique collision smooth spheres

+ The contact is **smooth**: the impulse is along the line of centres (at right angles to a wall), so the part across doesn't change.
+ Uniform spheres of the **same radius**, not rotating before or after.

## Go on
[Wall](solve:Further: Bounce, Wall or Floor)
[At an angle](solve:Further: Oblique Collision)
[In a line](note:MB2)
