ref: aqa E1, edexcel 5.1
group: aqa E: Trigonometry, edexcel 5 Trigonometry
find: sine rule cosine rule area of a triangle radians arc length sector segment ambiguous case obtuse angle unit circle convert degrees to radians radian triangel cosin
find: find the size of angle, find the perimeter of the sector, find the area of the shaded region, find the two possible values of angle, non right angled triangle

# Triangles, Radians, Sectors

```fig 96
poly 20 80 150 80 60 14 20 80 blue thick
text 10 80 "A"
text 156 80 "B"
text 60 6 "C" c
text 106 40 "a" red
text 30 40 "b" red
text 84 90 "c" red c
text 184 14 "a is opposite A."
text 184 34 "3 sides, or 2 sides and the"
text 184 50 "angle between: cosine rule"
text 184 70 "a side and its own angle:"
text 184 86 "sine rule"
```
$$a/sin(A)=b/sin(B)$$ learn
$$a^2=b^2+c^2-2b*c×cos(A)$$ learn
$$Area=1/2*a*b×sin(C)$$ learn
C is the angle **between** a and b.
For an angle from three sides:
$$cos(A)=(b^2+c^2-a^2)/(2b*c)$$

## The second angle
find: ambiguous case of the sine rule, obtuse, two possible triangles, 180 minus

sin θ and sin(180° − θ) are equal, so the sine rule can fit **two** triangles.
```fig 108
line 20 92 230 92 grey
line 20 92 140 20 blue thick
line 140 20 106 92 red thick
line 140 20 174 92 green thick
arc 140 20 79.6 236 304 grey dash
text 8 92 "A"
text 140 10 "C" c
text 106 102 "B" red c
text 176 102 "B" green c
text 240 30 "Red = green"
text 240 48 "in length."
text 240 72 "Red B is"
text 240 90 "180° − green B"
```
> A = 30°, a = 6, b = 10
1. The sine rule for B:
$$sin(B)=(10sin(30°))/6=0.8333$$
2. B = 56.4° or 180° − 56.4° = **123.6°**
3. Keep an angle only if A + B < 180°. Here both do.
+ Read the question for "obtuse", "acute" or "longest side".
! The cosine rule has no such second answer: cos is negative for an obtuse angle.

## Radians
find: convert, pi radians, degrees into radians, 1 radian

**180° = π radians.** 1 radian is about 57.3°. The angles of a triangle add up to **π**.
Degrees to radians: times $π/180$. Radians to degrees: times $180/π$.
One radian is the angle at the centre when the arc is as long as the radius.

| ° | 30 | 45 | 60 | 90 | 180 |
|---|---|---|---|---|---|
| rad | $π/6$ | $π/4$ | $π/3$ | $π/2$ | π |

## Arc, sector, segment
find: s = r theta, half r squared theta, arc length, perimeter of a sector, area of a segment, minor major

```fig 166
shape 141.4 74.0 137.1 64.3 131.5 55.3 124.7 47.2 116.8 40.1 108.0 34.2 98.5 29.5 88.4 26.3 77.9 24.4 67.3 24.0 56.8 25.2 fill:teal
arc 70 100 76 20 100 blue thick
line 70 100 141.4 74.0 blue thick
line 70 100 56.8 25.2 blue thick
line 141.4 74.0 56.8 25.2 red thick
arc 70 100 16 20 100
text 88 82 "θ"
text 104 98 "r"
text 50 62 "r"
text 128 36 "s"
text 176 14 "Arc: s = rθ" bold
text 176 50 "Sector:" bold
math 236 34 "1/2*r^2*θ"
text 176 103 "Triangle:" bold
math 240 87 "1/2*r^2*sin(θ)"
text 176 139 "Segment = sector"
text 176 157 "− triangle"
```
$$s=r*θ$$ learn
$$A=1/2*r^2*θ$$ learn
! θ must be in **radians**. The calculator too.
> r = 6 cm, θ = 1.2
- Arc: $6×1.2=7.2$ cm
- **Perimeter**: 7.2 + 6 + 6 = 19.2 cm
- Sector: $1/2×6^2×1.2=21.6$ cm²
- Triangle: $1/2×6^2×sin(1.2)=16.8$ cm²
- Segment, not rounded before: 4.82 cm²
! The perimeter of a sector has the two radii in it.

## Any angle
find: unit circle definition, sine and cosine of any angle, quadrants

On a circle of radius 1, turn θ anticlockwise from the x-axis. The point is **(cos θ, sin θ)**, and tan θ is the gradient of the line.
```fig 128
slider A 45 0 360 5 "θ"
view 22 8 118 104 -1 1 -1 1
circle 0 0 48 grey
line -1.15 0 1.15 0
line 0 -1.1 0 1.1
line 0 0 cos(A*0.0174533) sin(A*0.0174533) blue thick
line cos(A*0.0174533) 0 cos(A*0.0174533) sin(A*0.0174533) red thick
line 0 0 cos(A*0.0174533) 0 green thick
dot cos(A*0.0174533) sin(A*0.0174533) 3 blue
view
num 180 20 "θ = " A 3 "°"
num 180 46 "sin θ = " sin(A*0.0174533) 3
num 180 72 "cos θ = " cos(A*0.0174533) 3
```

## Go on
[Triangle: Sine, Cosine Rule](solve:Triangle: Sine, Cosine Rule)
[Arc and Sector](solve:Arc and Sector)
[Exact values and graphs](note:E3)
