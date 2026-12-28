ref: aqa MD6, edexcel FM2 1.3, ocr 6.05d, mei Mr7
group: Mechanics: Circular Motion, edexcel FM2: Motion in a Circle
option: Mechanics, edexcel FM2
find: mei Mr5
find: mei Mr6 Mr8
find: vertical circle complete circles string slack rod bead leaves the surface sphere loop the loop tension at the top conservation of energy ocr 6.05e 6.05f
find: show that the particle performs complete circles, find the angle when the string becomes slack, find the least value of u

# Vertical Circles

Always the same two lines: **energy** for the speed, **force towards the centre = $(m*v^2)/r$**. θ from the lowest point, speed u there:
> $v^2=u^2-2gr(1-cos(θ))$
> $T-mg*cos(θ)=(m*v^2)/r$
```fig 118
slider Q 60 0 180 15 "θ / °"
let S=sin(Q*pi/180)
let C=cos(Q*pi/180)
circle 90 58 48 grey dash
dot 90 58 2
line 90 58 90 106 grey dash
line 90 58 90+48*S 58+48*C blue thick
circle 90+48*S 58+48*C 6 full:blue
arrow 90+48*S 58+48*C 90+48*S 58+48*C+22 thick
num 200 20 "v² = u² − " 1-C 3 "× 2gr"
num 200 44 "T − mu²/r = " 3*C-2 3 "× mg"
text 200 72 "At the top: v² = u² − 4gr" grey
text 200 88 "T = mu²/r − 5mg" grey
```

## Does it go all the way round?
find: condition for complete circles, minimum speed at the lowest point

| | Must hold at the top | So |
|---|---|---|
| **string**, or **inside** a loop | T (or R) ≥ 0 | $u^2≥5gr$ |
| **rod**, bead on a wire, tube | v² ≥ 0 | $u^2≥4gr$ |

A string can only pull; a rod can also push. With u² = 4gr exactly, the rod's mass only just gets to the top: its speed there is 0. r = 0.5 m: string u ≥ 4.95, rod u ≥ 4.43 m s⁻¹.
! v = 0 at the top for a string. There it needs v² ≥ gr.

## If it doesn't
find: string goes slack, projectile motion after leaving the circle

- **u² ≤ 2gr:** it swings to and fro below the centre. Greatest height where v = 0.
- **2gr < u² < 5gr**, string: it goes slack above the centre, where **T = 0**. Then it is a projectile.
Example r = 0.5 m, u = 4 m s⁻¹:
1. T = 0: $v^2=-gr*cos(θ)$
2. Into the energy line: $u^2=gr(2-3cos(θ))$
3. $16=4.9(2-3cos(θ))$, $cos(θ)=-0.422$, **θ = 115°**

## Outside of a sphere
find: particle slides off a smooth sphere, loses contact

From rest at the top, α from the **upward** vertical:
1. $v^2=2gr(1-cos(α))$
2. $mg*cos(α)-R=(m*v^2)/r$
3. It leaves when **R = 0**: $cos(α)=2(1-cos(α))$
4. $3cos(α)=2$, **$cos(α)=2/3$**, α = 48.2°
+ R points **out** here, so it is mg cos α − R.

@ edexcel ocr mei
## Two accelerations
find: radial and tangential acceleration in vertical circular motion

- **Radial**, towards the centre: $v^2/r=r*ω^2$
- **Tangential**, along the circle: g sin θ, slowing it on the way up. Only the weight has a part along the circle.
@ all

## Marks
+ The energy equation, with "no friction, so energy is conserved".
+ $F=(m*v^2)/r$ along the radius, all forces.
+ The condition in words: "for complete circles T ≥ 0 at the top".

+ In real life there is air resistance: energy is lost, so the starting speed must be **greater** than the model says. Give an inequality.

## Go on
[Work one out](solve:Further: Vertical Circle)
[Energy](note:MC1)
