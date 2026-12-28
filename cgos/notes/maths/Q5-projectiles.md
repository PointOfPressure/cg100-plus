ref: aqa Q5, edexcel M7.5
group: aqa Q: Kinematics, edexcel M7 Kinematics
find: projectile projectiles range time of flight greatest height trajectory angle of projection horizontal vertical components parabola path thrown kicked
find: find the horizontal distance, find the speed and direction when it hits the ground, show that the equation of the path is, state an assumption, for how long is it above

# Projectiles

**Split it in two. t is the same in both.**
| Across | Up (positive) |
|---|---|
| speed **u cos θ**, constant | starts with **u sin θ** |
| a = 0 | a = **−g** |
| $x=u*cos(θ)*t$ | $y=u*sin(θ)*t-1/2*g*t^2$ |
As a vector the acceleration is **$-g*vec(j)$**.

```fig 138
clock Z 5
slider A 45 15 85 5 "θ in °"
let R=A*0.0174533
let F=40*sin(R)/9.8
let T=(Z+F-abs(Z-F))/2
view 14 8 194 98 0 45 0 22
axes "" ""
plot x*sin(R)/cos(R)-4.9*x^2/(400*cos(R)^2) 0 20*cos(R)*F blue
dot 20*cos(R)*T 20*sin(R)*T-4.9*T*T 4 red
view
text 214 14 "u = 20 m s⁻¹" bold
num 214 36 "time: " F 3 " s"
num 214 54 "range: " 20*cos(R)*F 3 " m"
num 214 72 "height: " (20*sin(R))^2/19.6 3 " m"
```

## Worked example
find: kicked at 20 m/s at 30 degrees, from the ground

> u = 20, θ = 30°, from the ground, g = 9.8
1. Across: $20cos(30°)=17.32$
2. Up: $20sin(30°)=10$
3. **Greatest height:** up speed 0, so $v^2=u^2+2a*s$ gives
$$0=10^2-19.6h$$
h = **5.10 m**
4. **Time of flight:** y = 0:
$$10t-4.9t^2=0$$
t = **2.04 s**
5. **Range:** **$17.32×2.04=35.3$** m
@ aqa
With g = 9.8 the last answers are 2 s.f.: 5.1 m, 2.0 s, 35 m.
@ all

## Speed and direction later
find: find the speed after 1.5 seconds, angle to the horizontal, velocity at impact

Across stays $u*cos(θ)$. Up: $v=u*sin(θ)-g*t$.
$$"speed"=sqrt("across"^2+"up"^2)$$
$$tan(α)="up"/"across"$$
**After 1.5 s, above:**
1. Up: $10-9.8×1.5=-4.7$
2. Speed: $sqrt(17.32^2+4.7^2)=17.9$ m s⁻¹
3. $tan(α)=4.7/17.32$: 15.2° below the horizontal
@ aqa
To 2 s.f.: 18 m s⁻¹, 15°.
@ all

## From a height
find: thrown from a cliff, horizontally, starts above the ground, y negative

Start 30 m up: it lands at **$y=-30$**. Thrown horizontally: $u*sin(θ)=0$.
**"How long is it higher than 3 m?"** Solve y = 3: two times. The answer is the difference.

## The path
find: equation of the trajectory, y = x tan theta - g x^2 / (2 u^2 cos^2), eliminate t

1. From x: $t=x/(u*cos(θ))$
2. Put it into $y=u*sin(θ)*t-1/2*g*t^2$:
**$$y=x*tan(θ)-(g*x^2)/(2u^2*cos^2(θ))$$**
Use $sec^2(θ)=1+tan^2(θ)$ to find θ: a quadratic in tan θ, often with two angles.

## General formulas
find: derive range formula, maximum range at 45 degrees, time of flight 2u sin theta / g

From the ground. They are not given: **derive** them.
1. **Time:** y = 0:
$$u*sin(θ)*t-1/2*g*t^2=0$$
$$t=(2u*sin(θ))/g$$
2. **Height:** up speed 0:
$$0=(u*sin(θ))^2-2g*h$$
$$h=(u^2*sin^2(θ))/(2g)$$
3. **Range:** across × time:
$$u*cos(θ)*t=(2u^2*sin(θ)*cos(θ))/g$$
**$$"range"=(u^2*sin(2θ))/g$$**
Greatest at θ = 45°.

## Assumptions
find: assumptions of the model, air resistance, particle, limitation

- **No air resistance**: with it the range and height are smaller.
- A **particle**: no size, no spin.
- g is constant, the ground is flat, no wind.

## Go on
[Projectiles](solve:Projectiles)
[Constant acceleration](note:Q3)
[Parametric models](note:C4)
