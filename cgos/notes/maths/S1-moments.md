ref: aqa S1, edexcel M9.1
group: aqa S: Moments, edexcel M9 Moments
find: moment moments turning effect beam plank rod seesaw tilting pivot support uniform non uniform centre of mass ladder newton metres
find: find the reaction at each support, the beam is on the point of tilting, find the distance, state how you have used that the rod is uniform, take moments about A

# Moments

**$$"moment"="force"×"distance"$$** learn
The **perpendicular** distance from the point. In N m.
**In equilibrium:**
- moments **clockwise = anticlockwise** about any point
- forces **up = down**, and left = right
**Uniform:** the weight acts at the **middle**, in a rectangle at its centre. **Rod, beam:** doesn't bend.

```fig 124
box 20 52 240 8 fill:yellow
poly 20 60 12 76 28 76 20 60 fill:blue black
poly 200 60 192 76 208 76 200 60 fill:blue black
arrow 20 50 20 20 blue thick
arrow 200 50 200 14 blue thick
arrow 140 60 140 98 red thick
arrow 260 60 260 88 red thick
text 28 24 "R" bold blue
text 208 20 "S" bold blue
text 146 94 "20g" bold red
text 266 84 "10g" bold red
text 20 90 "A" bold c
text 200 90 "C" bold c
text 262 42 "B" bold c
text 80 44 "2 m" c
text 170 44 "1 m" c
text 230 44 "1 m" c
text 284 22 "Uniform beam"
text 284 38 "20 kg, 4 m."
text 284 54 "10 kg at B."
```

## Reactions at two supports
find: beam on two supports, worked example, take moments to eliminate a force

> The beam above, supports at A and C
1. Moments about **A** (R has no moment there):
$$S×3=20g×2+10g×4$$
2. $3S=80g$, so **S = 261 N** (g = 9.8)
3. Up = down: $R+S=30g$, so **R = 32.7 N**
@ aqa
With g = 9.8 write 2 s.f.: 260 N and 33 N.
@ all
+ Take moments about the point where an unknown force acts. That force drops out.
+ Say about which point: "Moments about A:".

## About to tilt
find: on the point of tilting, about to turn, reaction is zero, how far can he walk

**When it is about to tilt about C, the reaction at the other support is 0.**
**Which mass at B tilts this beam?** About C:
$$20g×1=m*g×1$$
m = **20 kg**
For a person who walks: x from the support, solve for x.
**A string or rope** instead of a support: the same, with T.

## Something moves along it
find: child walks towards the support, what happens to the reaction, tension in the chain

**Towards** the point you take moments about: its distance gets **smaller**, so its moment does too, and the force that balances it gets smaller. **Away** from it: all three get larger.

## Not uniform
find: centre of mass, non-uniform rod, find the position of the centre of mass

The weight acts at an unknown distance x from one end. Use two facts (two reactions, or two cases) to find x.
@ edexcel
## Force at an angle
find: inclined force, perpendicular distance, component, resolve

**$$"moment"=F×d×sin(θ)$$**
θ is the angle between the force and the rod: the part across the rod × the distance.

## Ladder on a wall
find: ladder rough ground smooth wall, coefficient of friction, limiting equilibrium, climb

```fig 118
line 40 6 40 106 grey thick
line 40 106 190 106 grey thick
line 40 24 87.3 106 blue thick
arrow 40 24 76 24 green thick
arrow 87.3 106 87.3 62 green thick
arrow 87.3 106 54 106 red thick
arrow 63.7 65 63.7 98 black thick
text 82 24 "N (smooth wall)" green
text 94 66 "R" green bold
text 98 113 "F" red bold c
text 53 84 "W" bold c
text 75 99 "θ" c
text 200 24 "Up: R = W"
text 200 44 "Across: N = F"
text 200 64 "Moments about the foot"
```
> Uniform, length 2a, at θ = 60°, about to slip
1. Up: $R=W$. Across: $N=F$
2. Moments about the foot:
$$N×2a*sin(θ)=W×a*cos(θ)$$
3. Divide by $2a*sin(θ)$:
$$N=W/(2tan(60°))=0.289W$$
4. $F=μR$, so **μ = 0.289**
A person on it: one more weight, at their distance from the foot.
@ all
## Go on
[Moments](solve:Moments)
[Forces](note:R1)
[Units](note:P1)
