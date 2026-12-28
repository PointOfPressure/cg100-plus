ref: mei Tc2
boards: mei
group: Pure with Technology: Differential Equations
option: mei Pure with Technology
find: tangent field slope field direction field isocline Runge-Kutta method modified Euler method order 4 step length spreadsheet mei Tc1 Tc3 Tc4 Tc5 Tc6 Tc7 Tc8 Tc9 Tc10 rungekutta
find: sketch the tangent field, sketch the solution curve through the point, use the Runge-Kutta method with h = 0.1, state the spreadsheet formulae

# Tangent Fields, Runge-Kutta

$dy/dx=f(x,y)$: at every point the equation tells the **slope**. A short line with that slope at each point is the **tangent field**. A solution curve follows the lines.
```fig 140
view 16 4 220 134 0 3.2 0 3.2
axes "x" "y"
line 0.05 0.20 0.35 0.20
line 0.06 0.66 0.34 0.54
line 0.08 1.09 0.32 0.91
line 0.10 1.52 0.30 1.28
line 0.12 1.93 0.28 1.67
line 0.13 2.33 0.27 2.07
line 0.14 2.74 0.26 2.46
line 0.15 3.14 0.25 2.86
line 0.46 0.14 0.74 0.26
line 0.45 0.60 0.75 0.60
line 0.46 1.06 0.74 0.94
line 0.48 1.49 0.72 1.31
line 0.50 1.92 0.70 1.68
line 0.52 2.33 0.68 2.07
line 0.53 2.73 0.67 2.47
line 0.54 3.14 0.66 2.86
line 0.88 0.11 1.12 0.29
line 0.86 0.54 1.14 0.66
line 0.85 1.00 1.15 1.00
line 0.86 1.46 1.14 1.34
line 0.88 1.89 1.12 1.71
line 0.90 2.32 1.10 2.08
line 0.92 2.73 1.08 2.47
line 0.93 3.13 1.07 2.87
line 1.30 0.08 1.50 0.32
line 1.28 0.51 1.52 0.69
line 1.26 0.94 1.54 1.06
line 1.25 1.40 1.55 1.40
line 1.26 1.86 1.54 1.74
line 1.28 2.29 1.52 2.11
line 1.30 2.72 1.50 2.48
line 1.32 3.13 1.48 2.87
line 1.72 0.07 1.88 0.33
line 1.70 0.48 1.90 0.72
line 1.68 0.91 1.92 1.09
line 1.66 1.34 1.94 1.46
line 1.65 1.80 1.95 1.80
line 1.66 2.26 1.94 2.14
line 1.68 2.69 1.92 2.51
line 1.70 3.12 1.90 2.88
line 2.13 0.07 2.27 0.33
line 2.12 0.47 2.28 0.73
line 2.10 0.88 2.30 1.12
line 2.08 1.31 2.32 1.49
line 2.06 1.74 2.34 1.86
line 2.05 2.20 2.35 2.20
line 2.06 2.66 2.34 2.54
line 2.08 3.09 2.32 2.91
line 2.54 0.06 2.66 0.34
line 2.53 0.47 2.67 0.73
line 2.52 0.87 2.68 1.13
line 2.50 1.28 2.70 1.52
line 2.48 1.71 2.72 1.89
line 2.46 2.14 2.74 2.26
line 2.45 2.60 2.75 2.60
line 2.46 3.06 2.74 2.94
line 2.95 0.06 3.05 0.34
line 2.94 0.46 3.06 0.74
line 2.93 0.87 3.07 1.13
line 2.92 1.27 3.08 1.53
line 2.90 1.68 3.10 1.92
line 2.88 2.11 3.12 2.29
line 2.86 2.54 3.14 2.66
line 2.85 3.00 3.15 3.00
plot 2*e^(-x)+x-1 0 3.1 red thick
plot x 0 3.1 green dash
view
text 236 30 "dy/dx = x − y"
text 236 50 "red: through (0, 1)" red
text 236 70 "green: y = x," green
text 236 86 "slope 0" green
```

## Isoclines
find: isocline where the gradient is constant

An **isocline** joins points with the same slope: f(x, y) = c.
- For x − y = c: the straight lines y = x − c.
- On y = x − 1 the slope is 1, which is its own slope: that line is itself a solution.
**Maximum or minimum of solutions:** on the isocline f(x, y) = 0.

## Sketch a solution
1. Start at the point given and go both ways.
2. Stay parallel to the nearest lines. Curves don't cross.
3. Show what happens for large x: here y gets close to x − 1.

## Check a solution
find: verify the particular solution family of solutions

Is $y=2e^(-x)+x-1$ the solution through (0, 1)?
1. $dy/dx=-2e^(-x)+1$
2. $x-y=-2e^(-x)+1$: the same
3. At x = 0: y = 1. **Both** parts are needed.
All solutions: $y=A*e^(-x)+x-1$, one for each A.

## Step by step
find: euler method modified euler runge kutta order 2 order 4

**Euler:** new y = y + k₁
$$k_1=h*f(x,y)$$
**Modified Euler** (order 2): new y = y + $1/2*(k_1+k_2)$
$$k_2=h*f(x+h,y+k_1)$$
**Runge-Kutta** (order 4): new y = y + $1/6*(k_1+2k_2+2k_3+k_4)$
$$k_2=h*f(x+h/2,y+k_1/2)$$
$$k_3=h*f(x+h/2,y+k_2/2)$$
$$k_4=h*f(x+h,y+k_3)$$

All given. Each k is a slope × h; the new y uses a weighted mean of them.
$dy/dx=x+y$, y(0) = 1, one step h = 0.2:
- k₁ = 0.2, k₂ = 0.24, k₃ = 0.244, k₄ = 0.2888
- Runge-Kutta: $1+1/6*(0.2+0.48+0.488+0.2888)$ = **1.242 80** (exact 1.242 81)
- modified Euler: 1.24, Euler: 1.2

## In a spreadsheet
find: spreadsheet formulae for the columns

h in F1, x in A2, y in B2, for $dy/dx=x+y$:
```code
C2  =$F$1*(A2+B2)
D2  =$F$1*(A2+$F$1/2+B2+C2/2)
E2  =$F$1*(A2+$F$1/2+B2+D2/2)
F2  =$F$1*(A2+$F$1+B2+E2)
A3  =A2+$F$1
B3  =B2+(C2+2*D2+2*E2+F2)/6
```
+ In the answer: **one formula for each column**.
! h without the dollar signs: it moves when you copy down.

## How accurate?
Halve h and compare: the places that agree are likely right. A smaller h and a higher order usually help; far too small an h adds rounding errors and time.

## Go on
[Put numbers in](solve:Further: Euler's Method)
[Solve exactly](note:I1)
