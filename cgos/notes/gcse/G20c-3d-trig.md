ref: G20c
group: G: Geometry and measures
find: 3d pythagoras 3d trigonometry cuboid diagonal angle between a line and a plane pyramid sloping edge
find: work out the length of AG, find the angle between AG and the plane ABCD, height of the pyramid

# Pythagoras and Trig in 3-D

Find a **right-angled triangle** inside, draw it **flat**, on its own.
```fig 124
poly 20 100 100 100 100 50 20 50
line 20 50 60 22 140 22 100 50
line 140 22 140 72 100 100
line 20 100 60 72 140 72 dash grey
line 60 72 60 22 dash grey
line 20 100 140 72 red thick
line 140 72 140 22 blue thick
line 20 100 140 22 green thick
text 12 106 "A" c bold
text 150 78 "C" c bold
text 150 18 "G" c bold
text 60 108 "6" c
text 128 94 "4" c
text 10 76 "3" c
poly 200 100 320 100 320 30
line 200 100 320 100 red thick
line 320 100 320 30 blue thick
line 200 100 320 30 green thick
text 192 106 "A" c bold
text 330 106 "C" c bold
text 330 26 "G" c bold
text 260 110 "√52" c red
text 332 66 "3" c blue
```
1. Diagonal of the base: $AC^2=6^2+4^2=52$
2. $AG^2=52+3^2=61$, **AG = 7.81**
3. Angle of AG with the base: $tan(x)=3/sqrt(52)$, **x = 22.6°**
In one go: $AG=sqrt(6^2+4^2+3^2)$.
+ Keep $sqrt(52)$, don't round it.

## Angle between a line and a plane
find: angle with the base, shadow of the line

Drop a perpendicular from the top of the line to the plane. The angle is between the line and its **shadow** on the plane: here AC.

## Pyramid
find: square based pyramid, vertical height, sloping edge

> Square base 10, sloping edge 13. The top is above the **middle**.
1. Diagonal of the base: $sqrt(200)$, half: $sqrt(50)$
2. Height: $sqrt(169-50)=sqrt(119)$ = **10.9**
3. Edge and base: $cos(x)=sqrt(50)/13$, **x = 57.0°**
! Half of the side, 5. The edge starts at a corner, so half the **diagonal**.
A side **face**: there it is half of the side.

## Go on
[3-D: Line and Base](form:3-D: Line and Base)
[Pythagoras](note:G20)
[Cones, pyramids](note:G17b)
