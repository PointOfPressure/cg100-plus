ref: A15
group: A: Algebra
find: gradient of a curve area under a curve tangent chord estimate instantaneous rate of change average rate of change trapezium strips R15 R14
find: estimate the gradient at, work out an estimate for the acceleration at t = 5, use 4 strips of equal width, is your answer an overestimate or an underestimate, interpret your answer, rate of increase, rate of change at

# Gradient and Area of a Curve

| Asked | Do |
|---|---|
| rate **at** a moment | draw a **tangent**, find its gradient |
| **average** rate between two | draw the **chord**: join the two points |
| distance, total | **area** underneath, in strips |

## Tangent and chord
find: draw a tangent, instantaneous speed, average rate

```fig 142
view 40 8 210 122 0 6 0 13
axes "t" "d"
plot 0.33*x^2+0.5 0 6 blue thick
step 1
line 1.25 0 6 9.41 red thick
dot 3 3.47 4 red
step 2
line 1 0.83 5 8.75 green thick
dot 1 0.83 4 green
dot 5 8.75 4 green
step
view
step 1
text 225 40 "Tangent at t = 3:" red
text 225 60 "touches, same slope" red
cap **At** one moment. Take two points far apart **on the tangent**.
step 2
text 225 40 "Chord, t = 1 to 5" green
cap **Average** over a time: the two points on the curve.
```
$$"gradient"="change in y"/"change in x"$$
read with the **scales** of the axes.
+ The tangent drawn is a mark. Then a triangle on it.
! y ÷ x at the point. That is not the gradient.

## Area in strips
find: trapezium rule gcse, estimate the distance travelled, equal strips

> Speeds at t = 0, 2, 4, 6 s: 0, 7, 10, 11 m/s. Three strips, 2 wide.
1. Triangle: $1/2×2×7=7$
2. Trapezium: $1/2×(7+10)×2=17$
3. Trapezium: $1/2×(10+11)×2=21$
4. Distance ≈ **45 m**

```fig 110
view 40 6 200 92 0 7.8 0 12.5
axes "t / s" "v"
poly 0 0 2 7 2 0 fill:blue blue
poly 2 0 2 7 4 10 4 0 fill:blue blue
poly 4 0 4 10 6 11 6 0 fill:blue blue
curve 0 0 0.5 2.2 1 4.1 2 7 3 8.8 4 10 5 10.7 6 11 red thick
tick x 2 "2"
tick x 4 "4"
tick x 6 "6"
view
text 215 30 "The curve is above" red
text 215 48 "the straight tops:" red
text 215 66 "an underestimate" red
```

## Over or under?
find: explain why it is an underestimate

| Curve bends like | Strips give |
|---|---|
| ∩ | **under**estimate |
| U | **over**estimate |
+ "The straight tops lie below the curve, so it is an underestimate."

## What it means
| Graph | Gradient | Area |
|---|---|---|
| distance–time | speed | – |
| speed–time | acceleration | distance |
| volume–time | flow, litres per s | – |
| flow–time | – | volume |

## Go on
[Curve: Gradient, Area](form:Curve: Gradient, Area)
[Real-life graphs](note:A14)
