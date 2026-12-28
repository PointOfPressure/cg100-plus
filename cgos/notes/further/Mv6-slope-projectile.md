ref: mei Mv6
boards: mei
group: Mechanics: Variable Force
option: mei Mechanics
find: mei Mv7
find: projectile on an inclined plane up a slope down a slope range maximum range angle of projection mei Mv7
find: find the range up the plane, find the maximum range down the slope

# Projectile on a Slope

Axes **along** the slope and at **right angles** to it. Slope β, projected at α **to the slope**, up it:
| | Along | Across |
|---|---|---|
| start | V cos α | V sin α |
| acceleration | −g sin β | −g cos β |

> It lands when the distance across is 0.

## See it
```fig 134
slider A 30 10 60 5 "α / °"
let B=pi/6
let P=A*pi/180
let T=2*sin(P)/cos(B)
let R=T*cos(P)-T*T*sin(B)/2
view 10 4 270 112 0 1.444 0 0.6
line 0 0 0.95 0.95*0.5774 thick
line 0 0 0.95 0 grey dash
plot x*tan(P+B)-x^2/(2*cos(P+B)^2) 0 R*cos(B) blue thick
dot R*cos(B) R*sin(B) 4 red
view
text 290 40 "slope 30°"
num 282 60 "R = " R 2 " V²/g" red
```

## Method
1. Across: $0=V*sin(α)*t-1/2*g*cos(β)*t^2$, so
$$t=(2V*sin(α))/(g*cos(β))$$
2. Along:
$$R=V*cos(α)*t-1/2*g*sin(β)*t^2$$
**Down** the slope: the acceleration along it is **+g sin β**.
V = 20 m s⁻¹, β = 30°, α = 40°:
1. $t=(40sin(40))/(9.8cos(30))$ = **3.03 s** (angles in degrees)
2. $R=15.32×3.03-1/2×4.9×3.03^2$ = **23.9 m**
- The angle with the horizontal is α + β going up, not α. Read which one is given.
! g cos β for the acceleration along the slope.

## Maximum range
find: greatest range up the plane angle bisects

1. Put t in:
$$R=(2V^2*sin(α)*cos(α+β))/(g*cos^2(β))$$
2. $2sin(α)*cos(α+β)=sin(2α+β)-sin(β)$
3. Greatest when 2α + β = 90°: **$α=45-1/2*β$** (degrees)

| | Greatest range | At α = |
|---|---|---|
| up | $V^2/(g(1+sin(β)))$ | $45-1/2*β$ |
| down | $V^2/(g(1-sin(β)))$ | $45+1/2*β$ |

V = 20, β = 30°: up **27.2 m** at α = 30°, down 81.6 m.
+ The best direction halves the angle between the slope and the vertical.

## The model
No air resistance, a particle, g the same everywhere and in one direction.

## Go on
[Work one out](solve:Further: Projectile on a Slope)
[Path of a projectile](note:Mv3)
