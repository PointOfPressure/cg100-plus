ref: mei TC1
boards: mei
group: Pure with Technology: Curves
option: mei Pure with Technology
find: investigate curves family of curves asymptote cusp loop symmetry envelope oblique asymptote parametric polar cartesian chord tangent normal mei TC2 TC3 TC4 TC5 TC6 TC7 TC8 TC9 TC10 TC11 TC12
find: find the envelope of the family, show that the curve has a cusp, state a feature of the curve, describe the common features

# Investigating Curves

What to look for when a parameter changes:
- **symmetry**, where it crosses the axes
- **asymptotes** (also oblique), is it **bounded**?
- **loops**, **cusps**, points where it crosses itself
- number of branches, stationary points
+ Say for **which** values of the parameter: "for a > 1 there is a loop, for a = 1 a cusp, for a < 1 neither".

## Symmetry
find: line of symmetry of a curve polar parametric

| Nothing changes when | Symmetric |
|---|---|
| y becomes −y | in the x-axis |
| x becomes −x | in the y-axis |
| both do | rotation 180° about O |
| x and y swap | in y = x |
| polar: θ becomes −θ | in the initial line |

## Change the form
find: convert polar to parametric cartesian

- Polar r = f(θ): $x=f(θ)*cos(θ)$ and $y=f(θ)*sin(θ)$: **parametric** at once.
- Polar to cartesian: $r^2=x^2+y^2$, with $r*cos(θ)=x$ and $r*sin(θ)=y$.
- Parametric to cartesian: remove the parameter, often with $cos^2(t)+sin^2(t)=1$.

## Gradient
find: gradient of the tangent polar parametric dy/dx normal chord

$$dy/dx=(dy/dt)/(dx/dt)$$
Polar: use θ as t. Implicit: differentiate with y as a function of x, or let CAS do it.
**Chord** from t = p to t = q: gradient $(y(q)-y(p))/(x(q)-x(p))$; q → p gives the tangent.

## Asymptotes
find: oblique asymptote limit as x tends to infinity

1. Divide:
$$y=(x^2+1)/(x-1)=x+1+2/(x-1)$$
2. Bottom 0: vertical **x = 1**
3. Large x: oblique **y = x + 1**
In general y = mx + c with $m=lim_(x→∞) (y/x)$ and $c=lim_(x→∞) (y-mx)$.
Say from which side: $2/(x-1)>0$ for large x, so the curve is above the line.

## Cusp
find: show that there is a cusp at limit of the gradient

Two branches meet with the **same tangent**.
$x=t^2$ and $y=t^3$: $dy/dx=(3t^2)/(2t)=(3t)/2$.
1. The point t = 0 is (0, 0).
2. t → 0⁺ and t → 0⁻: both gradients → 0
3. Two branches (y > 0 and y < 0) with the common tangent y = 0: a cusp.
```fig 104
view 20 4 170 100 -0.2 1.7 -1.6 1.6
axes "x" "y"
plot x^1.5 0 1.35 blue thick
plot -x^1.5 0 1.35 blue thick
dot 0 0 3 red
view 200 4 350 100 -3 3 -2.2 2.6
axes "x" "y"
line 0.1 -2.1 3 2.25 grey
plot x^2/4 -2.9 2.9 red thick
line -1 -2 3 2 grey
line -3 -1.75 3 1.25 grey
line -3 1.25 1 -0.75 grey
line -3 2 1.4 -2.4 grey
text -0.2 1.7 "envelope" red c
```

## Envelope
find: envelope of a family of curves eliminate the parameter

The curve that **every** member of the family touches. For f(x, y, p) = 0:
1. Differentiate with p, x and y constant: ∂f/∂p = 0
2. Remove p from the two equations.

Lines $y=px-p^2$:
1. $f=y-px+p^2$
2. With p: $-x+2p=0$, so $p=x/2$
3. Into the line: $y=x^2/2-x^2/4$
**$$y=1/4*x^2$$**
With a parameter hard to remove: give x and y in terms of p.

## Arc length
Give the integral first (the question prints the formula, the booklet doesn't), then the value from the software.
[Arc length](note:E7)

## Go on
[Polar curves](note:G2)
[Tangent fields](note:Tc2)
