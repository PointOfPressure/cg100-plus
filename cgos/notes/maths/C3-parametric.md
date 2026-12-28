ref: aqa C3, edexcel 3.3
group: aqa C: Coordinate geometry, edexcel 3 Coordinate geometry
find: parametric equations parameter cartesian equation eliminate t curve x and y in terms of t ellipse
find: find the cartesian equation, show that the cartesian equation is, state the domain, convert between parametric and cartesian

# Parametric Equations

x and y are both given by a third letter, the **parameter** t (or θ). Each t gives one point.
**To get the Cartesian equation** (only x and y):
- **No sin or cos:** make t the subject of the easier one, put it into the other.
- **sin and cos:** use **$sin^2(θ)+cos^2(θ)=1$**, or $1+tan^2(θ)=sec^2(θ)$.

## Get rid of t
find: eliminate the parameter, express t in terms of x

> $x=2t+1$ and $y=t^2-3$
1. t from the first one:
$$t=(x-1)/2$$
2. Into the other:
**$$y=((x-1)/2)^2-3$$**

> $x=t+1/t$ and $y=t-1/t$
Square both and take away:
$$x^2-y^2=4$$

## With trig
find: x = 3cos t y = 2 sin t, circle in parametric form, double angle parametric, use an identity to

> $x=2+5cos(θ)$ and $y=-1+5sin(θ)$
1. cos and sin alone:
$$cos(θ)=(x-2)/5$$
$$sin(θ)=(y+1)/5$$
2. Square and add, times 25:
**$$(x-2)^2+(y+1)^2=25$$**
That is a circle.

| Equations | Curve |
|---|---|
| r cos θ, r sin θ | circle, radius r |
| a cos θ, b sin θ | ellipse |
The ellipse: $(x/a)^2+(y/b)^2=1$

> $x=sin(θ)$ and $y=cos(2θ)$
$$cos(2θ)=1-2sin^2(θ)$$
**$$y=1-2x^2$$**
and only for −1 ≤ x ≤ 1.

## Watch it being drawn
```fig 128
clock Z 6.283
view 20 10 190 118 -4 4 -2.7 2.7
axes "x" "y"
ell 0 0 63.75 40 blue
line 0 0 3*cos(Z) 2*sin(Z) grey
dot 3*cos(Z) 2*sin(Z) 4 red
view
text 210 24 "x = 3cos t" bold
text 210 46 "y = 2sin t" bold
num 210 72 "t = " Z 2
num 210 92 "x = " 3*cos(Z) 2
num 210 112 "y = " 2*sin(Z) 2
```

## The domain
find: range of values of x, part of the curve, restrict the domain, limits on the parameter

The values of t decide which **part** of the curve there is.
**x = 2t + 1 for 0 ≤ t ≤ 3** gives only 1 ≤ x ≤ 7.
+ Give the domain of x with the Cartesian equation when t is limited.
! Using only the ends can be wrong: x = cos t for 0 ≤ t ≤ 2π goes from −1 to 1, not from 1 to 1.

## Where does it cross?
find: where does the curve meet the axes, intersect a line, find the value of t at the point

- x-axis: solve **y = 0** for t, then find x. y-axis: solve **x = 0**.
- A line: put x and y in t into the line's equation and solve for t.
! The answer is a **point**: go from t back to x and y.

## Go on
[Parametric Curve](solve:Parametric Curve)
[Gradient of a parametric curve](note:G5)
[Area under a parametric curve](note:H3)
