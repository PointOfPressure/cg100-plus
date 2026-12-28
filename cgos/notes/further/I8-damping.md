ref: aqa I8, edexcel 9.8, ocr 4.10g, mei Pc16
group: Differential Equations
find: damped oscillations damping light critical heavy underdamped overdamped resistance proportional to velocity forced aqa I11 mei Pc17
find: describe the type of damping, show that the motion is critically damped, find the value of k for critical damping

# Damped Oscillations

A resistance proportional to the speed adds a term in $dx/dt$:
$$m*ddot(x)+r*dot(x)+k*x=0$$
| r² − 4mk | Roots | Damping |
|---|---|---|
| > 0 | two real | **heavy** (over) |
| = 0 | equal | **critical** |
| < 0 | complex | **light** (under) |

## What it looks like
```fig 120
view 14 4 350 116 -0.4 12.6 -1.1 1.2
axes "t" "x"
step 1
plot e^(-0.2*x)*cos(2*x) 0 12.4 blue thick
plot e^(-0.2*x) 0 12.4 red dash
plot -1*e^(-0.2*x) 0 12.4 red dash
cap **Light:** it oscillates, the amplitude dies away
step 2
plot (1+1.5*x)*e^(-1.5*x) 0 12.4 blue thick
cap **Critical:** back to rest as fast as possible, no oscillation
step 3
plot 1.1*e^(-0.3*x)-0.1*e^(-3.3*x) 0 12.4 blue thick
cap **Heavy:** back slowly, no oscillation
```

## Worked example
find: solve x'' + 2x' + 10x = 0 released from rest

$ddot(x)+2*dot(x)+10x=0$, x = 3 and at rest at t = 0
1. $λ^2+2λ+10=0$: λ = −1 ± 3i, light damping
2. $x=e^(-t)*(A*cos(3t)+B*sin(3t))$, A = 3
3. $dot(x)=0$ at t = 0: −A + 3B = 0, B = 1
4. **$x=e^(-t)*(3cos(3t)+sin(3t))$**
+ The time from one greatest value to the next is $(2π)/3$: the 3 comes from the imaginary part.

## For what value is it critical?
$2*ddot(x)+r*dot(x)+8x=0$: $r^2-4×2×8=0$, r = **8** (r > 0).

## Set up the equation
find: damping force proportional to velocity derive

1. Force = mass × acceleration, along +x
2. Spring −kx, damping −r × velocity: both against
3. $m*ddot(x)=-k*x-r*dot(x)$, then all to one side
! A plus sign for the resistance. The resistance is always opposite to the velocity.

## Forced
find: forced oscillation, resonance, steady state

With f(t) on the right, x = CF + PI. The CF dies away; the **PI is what remains** for large t.

## Words
+ "Light damping, as the auxiliary equation has complex roots."
+ "As t → ∞, x → 0: it comes to rest at the equilibrium position."

## Go on
[Work one out](solve:Further: Springs and Damping)
[Without damping](note:I7)
[Second order equations](note:I2)
