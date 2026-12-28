ref: mei Mv3
boards: mei
group: Mechanics: Variable Force
option: mei Mechanics
find: mei Mk1 Mk2 Mv1 Mv2 Mv4 Mv5
find: motion with vectors position velocity acceleration cartesian equation of the path eliminate t trajectory of a projectile bounding parabola mei Mv1 Mv2 Mv4 Mv5 mei Mk1 Mk2 Mk3
find: find the cartesian equation of the path, find the possible angles of projection, find the force acting on the particle at time t

# Motion with Vectors, Paths

- Velocity $v=dot(r)$, acceleration $a=ddot(r)$: differentiate **each part**. Integrate each part to go back, + a constant **vector**.
- Force **F** = m**a**
- Path: get t from x and put it into y.

## Worked example
find: vector force newtons second law find position

2 kg, F = 12t **i** − 4 **j** N. At t = 0: v = 3**j**, at the origin.
1. **a** = 6t **i** − 2 **j**
2. **v** = $3t^2$ **i** + (3 − 2t) **j**
3. **r** = $t^3$ **i** + $(3t-t^2)$ **j**
4. At t = 2: v = 12**i** − **j**, speed $√(12^2+1^2)$ = **12.0 m s⁻¹**
! The constant of integration left out: at t = 0 it gives v = 3**j**.

## Path of a projectile
find: equation of trajectory tan alpha quadratic

1. Across: $x=V*cos(α)*t$, so $t=x/(V*cos(α))$
2. Up: $y=V*sin(α)*t-1/2*g*t^2$
3. Put t in, $1/cos^2(α)=1+tan^2(α)$:
$$y=x*tan(α)-(g*x^2*(1+tan^2(α)))/(2V^2)$$

V = 25, through (30, 10):
1. $10=30T-7.056(1+T^2)$, T = tan α
2. $7.056T^2-30T+17.056=0$
3. T = 0.676 or 3.576: **34.1° or 74.4°**
+ Two angles, one low, one high. No real roots: out of reach.

## Which points can be reached?
find: bounding parabola envelope

The quadratic in T needs discriminant ≥ 0:
$$y≤V^2/(2g)-(g*x^2)/(2V^2)$$
```fig 136
slider A 60 10 85 5 "α / °"
let P=A*pi/180
view 20 4 300 128 0 1.267 0 0.56
axes "x" "y"
plot 0.5-x^2/2 0 1 red dash
plot x*tan(P)-x^2/(2*cos(P)^2) 0 abs(sin(2*P)) blue thick
text 0.78 0.42 "the limit" red
```

## Go on
[Work one out](solve:Further: Projectile, Trajectory)
[Vectors](solve:Further: Motion with Vectors)
[On a slope](note:Mv6)
