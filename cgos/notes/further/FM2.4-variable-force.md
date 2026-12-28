ref: edexcel FM2 4.1, ocr 6.06a, mei Mv8
boards: edexcel ocr mei
group: Mechanics: Variable Force, edexcel FM2: Further Dynamics
option: edexcel FM2, ocr Mechanics, mei Mechanics
find: edexcel FM2 5.1, mei Mv9 Mv10
find: variable force resistance proportional to v kv v squared acceleration v dv/dx dv/dt terminal velocity terminal speed differential equation motion mei Mv9 Mv10 inverse square law gravitation
find: a particle moves under the action of a variable force, resistance of magnitude kv, show that v dv/dx =, find the distance travelled before it comes to rest, find v in terms of x

# Variable Force

F = ma, with the acceleration written the way the question needs:
| Force in terms of | Wanted | Use a = |
|---|---|---|
| t | v or x | $dv/dt$ |
| x | v | $v*dv/dx$ |
| v | the **time**, v and t | $dv/dt$ |
| v | the **distance**, v and x | $v*dv/dx$ |

! Constant acceleration formulas (suvat). They are wrong as soon as the force changes.

## Method
find: separate the variables

1. Draw the forces, choose the positive direction.
2. F = ma with the right a. A resistance has a **minus** when moving in the positive direction.
3. Separate the variables (or use an integrating factor).
4. Integrate both sides, + c.
5. Put in the start values to find c.

## Resistance proportional to v
find: resistance kv slows down comes to rest

2 kg, 8 m s⁻¹, only force: resistance 0.5v N.
**Distance:**
1. $2v*dv/dx=-0.5v$, so $dv/dx=-0.25$
2. v = 8 − 0.25x
3. v = 0 at x = **32 m**
**Time:**
1. $2*dv/dt=-0.5v$
2. Separate, integrate: $ln(v)=-0.25t+ln(8)$
3. **$v=8e^(-0.25t)$**: it never quite stops, but goes no further than 32 m.

## Falling: terminal speed
find: terminal velocity limiting speed falls from rest air resistance

At the **terminal speed** the forces balance: a = 0. It is approached, not reached.
0.5 kg, resistance v N, from rest:
1. $0.5*dv/dt=4.9-v$
2. v = 4.9 m s⁻¹ makes a = 0: terminal speed
3. Separate: $∫1/(4.9-v)*dv=∫2*dt$
4. $-ln(4.9-v)=2t-ln(4.9)$
5. **$v=4.9(1-e^(-2t))$**
```fig 100
view 34 6 300 88 0 2.5 0 5.8
axes "t" "v"
line 0 4.9 2.5 4.9 red dash
plot 4.9*(1-e^(-2*x)) 0 2.45 blue thick
text 1.6 5.4 "terminal speed" red
```

## Resistance v², distance wanted
find: resistance proportional to the square of the speed

0.5 kg falls from rest, resistance 0.1v² N:
1. $v*dv/dx=9.8-0.2v^2$
2. Separate:
$$∫v/(9.8-0.2v^2)*dv=∫1*dx$$
3. $-2.5ln(9.8-0.2v^2)=x+c$, with $c=-2.5ln(9.8)$
4. **$v^2=49(1-e^(-0.4x))$**
+ The top is a multiple of the derivative of the bottom: ln.
@ edexcel

## Gravitation
find: inverse square law gravity rocket escape speed earth radius R

Attraction = $k/x^2$, x from the **centre** of the planet. At the surface x = R it is the weight: $k/R^2=mg$, so **$k=mgR^2$**.
1. $v*dv/dx=-(gR^2)/x^2$
2. $v^2/2=(gR^2)/x+c$
3. v = u at x = R:
**$$v^2=u^2-2gR+(2gR^2)/x$$**
It never comes back if u² ≥ 2gR. With R = 6.4 × 10⁶ m and g = 9.8 that is u ≥ **11 200 m s⁻¹**.
! x measured from the surface. The law needs the distance from the centre.
@ mei

## Check a given solution
find: verify the solution satisfies the differential equation

1. Differentiate the solution and put both into the equation: left = right.
2. Show that it fits the start values too.
Both parts are needed.
@ all

## Go on
[Work one out](solve:Further: Variable Force)
[Terminal speed](solve:Further: Differential Equation)
[SHM](note:I7)
@ edexcel ocr
[Work done by a force](note:MC4)
@ all
