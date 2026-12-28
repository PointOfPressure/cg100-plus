ref: aqa ME6, edexcel FM2 3.3b, ocr 6.04e2, mei Md11
group: Mechanics: Centres of Mass, Moments, edexcel FM2: Centres of Mass, Statics
option: Mechanics, edexcel FM2
find: rigid body equilibrium moments couple ladder rod hinge resolve equivalent system of forces resultant three forces concurrent line of action mei Md12 Md13 Md14 Md15 aqa couple moment about any point
find: show that the system of forces is equivalent to a couple, find the magnitude and direction of the force at the hinge, find the least value of mu for the ladder

# Moments and Couples

**In equilibrium:** the forces balance in two directions **and** the moments about any one point balance. Moment = force × **perpendicular** distance (N m).

## A ladder
find: uniform ladder rough ground smooth wall

```fig 128
line 40 114 250 114 thick
line 50 8 50 114 thick
line 50 24 130 114 blue thick
arrow 50 24 92 24 red thick
text 96 24 "S" red
arrow 130 114 130 74 red thick
text 134 70 "R" red
arrow 130 114 92 114 red thick
text 104 123 "F" red
arrow 90 69 90 106 thick
text 84 88 "mg" r
arc 130 114 22 131 180
text 100 104 "θ"
text 190 20 "smooth wall: only S,"
text 190 36 "at right angles to it"
text 190 60 "R = mg"
text 190 76 "F = S"
```
Length 2a, mass m, θ to the ground. Moments about the foot:
1. $S×2a*sin(θ)=mg×a*cos(θ)$
2. Divide by 2a sin θ:
$$S=(mg)/(2tan(θ))$$
3. F ≤ μR with F = S and R = mg:
**$$μ≥1/(2tan(θ))$$**
For θ = 60°: μ ≥ 0.289
+ Take moments where the most unknown forces meet: they drop out.
! F = μR when it isn't about to slip. In general F ≤ μR.

## A hinge
find: reaction at the hinge, magnitude and direction

Two unknown parts, X across and Y up. Moments about the hinge give the other force; then X and Y by resolving. Size $√(X^2+Y^2)$, angle $tan^(-1)(Y/X)$.

## Couples
find: couple, equivalent to a couple, moment of a couple

Couple :: two equal and opposite forces that don't act along the same line. The total force is 0, but it turns the body.
Moment = **one force × the distance between the lines**, the same about **every** point.

## Show that a system is a couple
1. Resolve in two directions: both totals are **0**.
2. Moments about any point: **not 0**. That is the couple.
+ Both lines are needed for full marks. Give the sense: clockwise or anticlockwise.

## One force instead
find: reduce to a single force, line of action

If the total force is not 0, the system is one force R. Its line: moment of the system about O = Rd.
+ A force R together with a couple G is the same force moved sideways by $G/R$.

## Moment as a vector
find: moment of a force about the origin vector r x F magnitude of the moment

Moment about O = **r × F**, r from O to any point on the force's line.
F = (2, −1, 3) acts at (1, 2, 0):
$$col(1,2,0)×col(2,-1,3)=col(6,-3,-5)$$
Size $√(6^2+3^2+5^2)=√70$ = **8.37 N m**.
! F × r has the wrong sign.
[Vector product](note:F5)

## Three forces
A body in equilibrium under just three forces that aren't parallel: their lines meet in **one point**. Often quicker than moments.

## Go on
[Ladder, rod](solve:Further: Rod or Prism, Rough Wall)
[Couples](solve:Further: Forces and a Couple)
[Hinge](solve:Further: Rod, Peg or Hinge)
[Toppling](note:ME5)
