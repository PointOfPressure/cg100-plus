ref: aqa MB3, edexcel FM1 1.2, ocr 6.03e, mei Mi1
group: Mechanics: Momentum and Collisions, edexcel FM1: Momentum and Impulse
option: Mechanics, edexcel FM1
find: mei Mi2 Mi3
find: impulse change in momentum Ft = mv - mu variable force integral of F dt force time graph vectors ocr 6.03f 6.03g 6.03h aqa MB4
find: find the magnitude of the impulse, find the average force, the bat exerts an impulse on the ball

# Impulse

$$I=F*t=m*v-m*u$$ learn
Impulse = change in momentum. Unit **N s**. A **vector**: its direction counts.

## In a line
0.2 kg hits a bat at 15 m s⁻¹ and goes back at 25 m s⁻¹.
1. + is away from the bat: u = −15, v = 25
2. I = 0.2 × 25 − 0.2 × (−15) = **8 N s**
3. In contact for 0.04 s: average force 8 ÷ 0.04 = **200 N**
! 0.2 × (25 − 15) = 2. The speeds are in opposite directions: they add.

## Vectors
find: impulse with i and j, find the velocity after the impulse

0.5 kg with 6i − 2j gets the impulse (2i + 5j) N s:
1. 2i + 5j = 0.5v − 0.5(6i − 2j)
2. **v = 10i + 8j m s⁻¹**
Size $√(10^2+8^2)=12.8$, angle $tan^(-1)(8/10)=38.7$° to i.
+ Or draw the triangle mu + I = mv and use the cosine rule.

## Force that changes
find: impulse of a variable force, integrate force with respect to time, area under a force-time graph

@ aqa ocr mei
$$I=∫F*dt$$ learn
$F=6t-3t^2$ from 0 to 2 s:
$$I=∫_0^2 (6t-3t^2)*dt$$
$$=[3t^2-t^3]_0^2$$
**$$=4$$**
in N s.
@ all
It is the **area** under the force-time graph.
```fig 92
view 40 6 300 84 -0.15 2.4 -0.4 3.4
axes "t / s" "F / N"
plot 6*x-3*x^2 0 2 blue thick fill:blue
tick x 2 "2"
tick y 3 "3"
```

## In a collision
The two impulses are equal and opposite (Newton's third law), so the total momentum stays the same. Take one particle alone to find the impulse.

## Go on
[Work one out](solve:Further: Impulse and Momentum)
[Momentum](note:MB1)
