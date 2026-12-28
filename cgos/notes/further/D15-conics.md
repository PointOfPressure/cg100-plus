ref: aqa D15, edexcel FP1 4.1
boards: aqa edexcel
option: edexcel FP1
group: Further Algebra and Functions
find: conics conic sections parabola ellipse hyperbola rectangular hyperbola xy=c^2 y^2=4ax asymptotes standard equation elipse
find: sketch the graph, state the equations of the asymptotes of the hyperbola

# Conics

| Curve | Equation | Crosses the axes |
|---|---|---|
| Parabola | $y^2=4ax$ | (0, 0) |
| Ellipse | $x^2/a^2+y^2/b^2=1$ | (±a, 0), (0, ±b) |
| Hyperbola | $x^2/a^2-y^2/b^2=1$ | (±a, 0) only |
| Rectangular hyperbola | $xy=c^2$ | nowhere |

@ aqa
The first three are given, with their parametric forms and the hyperbola's asymptotes. Learn xy = c².
@ edexcel
All four are given, with their parametric forms and asymptotes.
@ all

## See them
```fig 140
view 60 4 300 136 -6 6 -3.3 3.3
axes
step 1
plot 2*sqrt(x) 0 2.7 blue thick
plot -2*sqrt(x) 0 2.7 blue thick
cap Parabola y² = 4x: vertex O, the x-axis is its line of symmetry
step 2
plot 2*sqrt(1-x^2/16) -4 4 blue thick
plot -2*sqrt(1-x^2/16) -4 4 blue thick
text 4.2 0.4 "a" 
text 0.2 2.4 "b"
cap Ellipse x²/16 + y²/4 = 1: a = 4, b = 2
step 3
plot sqrt(x^2/4-1) 2 6 blue thick
plot -1*sqrt(x^2/4-1) 2 6 blue thick
plot sqrt(x^2/4-1) -6 -2 blue thick
plot -1*sqrt(x^2/4-1) -6 -2 blue thick
plot x/2 -6 6 red dash
plot -1*x/2 -6 6 red dash
cap Hyperbola x²/4 − y² = 1, asymptotes y = ±x/2
step 4
plot 1/x 0.3 6 blue thick
plot 1/x -6 -0.3 blue thick
cap Rectangular hyperbola xy = 1: the axes are its asymptotes
```

## Asymptotes
find: asymptotes of a hyperbola

**$$y=b/a*x$$**
**$$y=-b/a*x$$**
Swap 1 for 0 in $x^2/a^2-y^2/b^2=1$ and solve: that gives them, if you forget.
+ $y^2/b^2-x^2/a^2=1$ opens up and down. Its asymptotes are the same two lines.

## Parametric
| Curve | Point |
|---|---|
| Parabola | $(at^2,2at)$ |
| Ellipse | $(a*cosθ,b*sinθ)$ |
| Hyperbola | $(a*secθ,b*tanθ)$ |
| Hyperbola, another way | $(±a*coshθ,b*sinhθ)$ |
| $xy=c^2$ | $(ct,c/t)$ |

## Where a line meets one
find: tangent to a conic, line intersects the ellipse discriminant

Put y = mx + c into the equation: a quadratic in x. **b² − 4ac** > 0: two points, 0: a **tangent**, < 0: none.
For the tangent at a known point, the gradient is $dy/dx$: differentiate the equation as it stands, or use
$$dy/dx=dy/dt÷dx/dt$$

## Go on
[Work one out](solve:Further: Conics, Asymptotes)
@ aqa
[Moved and turned](note:D16)
@ all
