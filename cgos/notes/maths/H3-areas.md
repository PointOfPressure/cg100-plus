ref: aqa H3, edexcel 8.3
group: aqa H: Integration, edexcel 8 Integration
find: area under a curve area between two curves area below the x-axis negative area shaded region parametric area enclosed by curve and line
find: find the area of the shaded region, find the area bounded by the curve and the x-axis, show that the area is, exact area

# Areas

```fig 134
view 10 6 112 84 -0.4 3.4 -1.4 3.6
plot x^2-2*x 0 2 fill:red red thick
plot x^2-2*x 2 3 fill:blue blue thick
axes "" ""
view 128 6 230 84 -1.6 2.6 -0.6 4.6
plot x+2 -1 2 fill:green green
plot x^2 -1 2 full:white
plot x^2 -1.5 2.15 blue thick
line -1.5 0.5 2.4 4.4 red thick
axes "" ""
view 248 6 350 84 -0.4 3.4 -0.4 3.6
plot 0.35*x^2+0.4 0.8 2.8 fill:blue blue thick
axes "" ""
view
text 60 96 "two parts" c
text 60 110 "add the sizes" c
text 180 96 "between" c
text 180 110 "top − bottom" c
math 270 92 "∫y*dx"
```
- **Under the axis the integral is negative.** The area is its size.
- **Between two graphs:** $∫("top"-"bottom")*dx$, from crossing to crossing.
- **First find where it crosses** the axis or the other graph.

## Above and below
find: split the integral at the root, total area, integral is zero but the area is not

> $y=x^2-2x$ from x = 0 to 3
1. It crosses at x = 0 and x = 2
2. From 0 to 2:
$$[x^3/3-x^2]_0^2=8/3-4=-4/3$$
3. From 2 to 3:
$$[x^3/3-x^2]_2^3=(9-9)-(8/3-4)=4/3$$
4. Add the sizes: **$4/3+4/3=8/3$**
! The integral from 0 to 3 in one go gives 0. That is not the area.

## Between a line and a curve
find: area enclosed between y = x^2 and y = x+2, subtract, triangle or trapezium minus integral

> $y=x+2$ and $y=x^2$
1. Where they cross: $x^2=x+2$
2. $(x-2)(x+1)=0$, so x = −1 or x = 2
3. Top less bottom:
$$∫_(-1)^2 (x+2-x^2)*dx$$
4. Integrate:
$$=[x^2/2+2x-x^3/3]_(-1)^2$$
5. Put the ends in:
$$=(2+4-8/3)-(1/2-2+1/3)$$
**$$=9/2$$**
The part under the axis needs no extra care here: top − bottom is always ≥ 0.
A line with the axes makes a **triangle** or trapezium: often quicker than an integral.

## Parametric curves
find: area under a parametric curve, y dx/dt dt, change the limits to t

$$∫y*dx/dt*dt$$ learn
> $x=t^2$ and $y=2t$, from x = 0 to x = 9 (above the axis)
1. $dx/dt=2t$
2. **Limits:** x = 0 is t = 0, x = 9 is t = 3
3. Put them in:
$$∫_0^3 2t×2t*dt=∫_0^3 4t^2*dt$$
4. Integrate:
**$$=[(4t^3)/3]_0^3=36$$**
! The limits must be values of **t**. The start is the t for the left end.

## Go on
[Area Between](solve:Area Between)
[Parametric Curve](solve:Parametric Curve)
[Search: area under a curve](search:area under a curve)
