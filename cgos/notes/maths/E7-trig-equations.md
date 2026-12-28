ref: aqa E7, edexcel 5.7
group: aqa E: Trigonometry, edexcel 5 Trigonometry
find: solve trig equations trigonometric equation solutions in the interval sin x = cos x = tan x = general quadratic in sin cast diagram multiple angles missing solutions
find: solve for 0 < x < 360, 0 to 2 pi, find all the solutions, giving your answers to 1 decimal place, explain the error the student has made, hence solve

# Trig Equations

1. Get **one** of sin, cos or tan equal to a number.
2. Take the inverse: that is the **first** answer.
3. Find the **second** one from the table.
4. Add or take away 360° (tan: 180°) until you leave the range.

| Equation | Second answer |
|---|---|
| sin x = k | **180° − x** |
| cos x = k | **360° − x** (or −x) |
| tan x = k | **180° + x** |
In radians use π for 180° and 2π for 360°. No answer when k is over 1 or under −1 (sin and cos).

## See why
find: graph of sin x and a line, how many solutions, symmetry, number of solutions

```fig 118
slider K 0.5 0.1 0.9 0.1 "k"
view 14 8 350 90 0 360 -1.2 1.2
axes "" ""
plot sin(x*0.0174533) 0 360 blue thick
line 0 K 360 K red
line asin(K)*57.29578 0 asin(K)*57.29578 K red dash
line 180-asin(K)*57.29578 0 180-asin(K)*57.29578 K red dash
dot asin(K)*57.29578 K 4 red
dot 180-asin(K)*57.29578 K 4 red
tick x 180 "180"
tick x 360 "360"
view
num 24 74 "x = " asin(K)*57.29578 3 "°"
num 92 74 "or " 180-asin(K)*57.29578 4 "°"
```
The two answers sit at equal distances from the ends, 0° and 180°.
```fig 112
line 20 56 130 56
line 75 6 75 106
text 98 34 "All" c bold
text 52 34 "Sin" c bold
text 52 80 "Tan" c bold
text 98 80 "Cos" c bold
text 134 56 "0°"
text 82 8 "90°"
text 150 20 "The quadrant diagram says"
text 150 38 "which ratio is positive where."
text 150 62 "It gives the same answers"
text 150 80 "as the graph. Use either."
```

## A changed angle: 2x, x + 30
find: sin 2x = , cos(3x - 20), multiple angles, change the interval, multiply the range

> $sin(2x-30°)=0.5$ for 0° ≤ x ≤ 360°
1. **Change the range first:** 2x − 30° goes from −30° to 690°
2. 2x − 30° = 30°, 150°, 390°, 510°
3. Add 30°: 60°, 180°, 420°, 540°
4. Halve: **x = 30°, 90°, 210°, 270°**
! Find all the values of the **whole bracket** first, and only then x. Else you lose half of them.

## A quadratic
find: 2 cos^2 x + 3 sin x = 3, factorise, quadratic equation in sin x, tan squared

> $2cos^2(x)+3sin(x)=3$ for 0° ≤ x ≤ 360°
1. Swap $cos^2(x)$ for $1-sin^2(x)$:
$$2-2sin^2(x)+3sin(x)=3$$
2. All on one side, then factorise:
$$2sin^2(x)-3sin(x)+1=0$$
$$(2sin(x)-1)(sin(x)-1)=0$$
3. $sin(x)=1/2$ gives **30° and 150°**.
4. sin x = 1 gives **90°**.
+ If one factor gives sin x = 2, say "no solutions, because −1 ≤ sin x ≤ 1".

## What to do first
find: which identity to use, different angles, sin and cos in one equation, never divide by sin x

| You see | Use |
|---|---|
| $a*sin(x)=b*cos(x)$ | $tan(x)=b/a$ |
| sin²x and cos x | $sin^2(x)=1-cos^2(x)$ |
| sec²x and tan x | $sec^2(x)=1+tan^2(x)$ |
| sin 2x and cos x | $sin(2x)=2sin(x)*cos(x)$ |
| cos 2x and sin x | $cos(2x)=1-2sin^2(x)$ |
| cos 2x and cos x | $cos(2x)=2cos^2(x)-1$ |
| a sin x + b cos x = c | $R*sin(x+α)=c$ |
! **Never divide by something that can be 0.** For $sin(2x)=cos(x)$:
$$2sin(x)*cos(x)-cos(x)=0$$
$$cos(x)*(2sin(x)-1)=0$$
Dividing by cos x loses 90° and 270°.
! Squaring both sides makes false answers: put every one back into the first equation.

## With R sin(x + α)
find: solve 3 sin x + 4 cos x = 2

> $3sin(x)+4cos(x)=2$, 0° ≤ x ≤ 360°
1. As $R*sin(x+α)$, then divide by 5:
$$5sin(x+53.13°)=2$$
$$sin(x+53.13°)=0.4$$
2. x + 53.13° goes from 53.13° to 413.13°
3. In that range: 156.42° and 383.58° (23.58° is too small)
4. **x = 103.3° or 330.4°**

## Go on
[Trig Equation](solve:Trig Equation)
[Compound and double angles](note:E6)
[Graphs and symmetry](note:E3)
