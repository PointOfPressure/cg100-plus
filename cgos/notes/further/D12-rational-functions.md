ref: aqa D12
boards: aqa
group: Further Algebra and Functions
find: rational function graph (ax+b)/(cx+d) asymptote asymptotes horizontal vertical oblique quadratic over quadratic sketch curve
find: aqa D13 find the equations of the asymptotes, sketch the curve with equation, intersect the asymptote, asymtote assymptote

# Rational Functions

**Vertical asymptotes:** the bottom is 0. **Horizontal:** what y tends to for large x. **Intercepts:** x = 0, and the top = 0.
$$y=(ax+b)/(cx+d)$$
Asymptotes **$x=-d/c$** and **$y=a/c$**.

## Linear over linear
$$y=(2x-3)/(x+1)$$
```fig 140
view 40 4 320 136 -8 6 -5 9
axes
plot (2*x-3)/(x+1) -8 -1.72 blue thick
plot (2*x-3)/(x+1) -0.28 6 blue thick
line -1 -5 -1 9 red dash
line -8 2 6 2 red dash
dot 1.5 0 3
dot 0 -3 3
cap Asymptotes x = −1 and y = 2, through (1.5, 0) and (0, −3)
```

## Quadratics
find: quadratic over quadratic, horizontal asymptote

| Degrees | For large x |
|---|---|
| top = bottom | y → ratio of the x² numbers |
| top < bottom | y → 0 |
| top one more | an **oblique** asymptote |

$y=(x^2-4)/(x^2-1)$ has x = 1, x = −1 and y = 1. Through (±2, 0) and (0, 4).
+ Bottom with no real roots: no vertical asymptote.
+ The curve **may cross** a horizontal or oblique asymptote. Put y = the asymptote and solve: no solution means it doesn't cross.

## Oblique asymptotes
find: oblique asymptote, slant asymptote, divide out

1. Divide:
$$y=(x^2+1)/(x-1)=x+1+2/(x-1)$$
2. For large x the fraction → 0: the asymptote is **y = x + 1**.
```fig 150
view 60 4 300 146 -6 8 -8 12
axes
plot x+1+2/(x-1) -6 0.79 blue thick
plot x+1+2/(x-1) 1.21 8 blue thick
plot x+1 -6 8 red dash
line 1 -8 1 12 red dash
```

## A sketch step by step
1. Asymptotes, dashed, with equations.
2. Intercepts with both axes.
3. Stationary points if asked (from the possible values of y).
4. Near each vertical asymptote: is y large and + or large and −? Put in x just left and just right.
5. Join up, bending towards the asymptotes.

## Go on
[Work one out](solve:Further: Rational Function)
[Possible values of y](note:D14)
