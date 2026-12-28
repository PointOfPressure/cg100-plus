ref: aqa D10, edexcel FP1 7.1b
boards: aqa edexcel
option: edexcel FP1
group: Further Algebra and Functions
find: modulus graph y=|f(x)| y=f(|x|) absolute value solve modulus equation inequality sketch modulas
find: solve |x^2 - 4| > 3x, sketch the graph of y = |f(x)|

# Modulus Graphs

**y = |f(x)|:** the parts below the x-axis are reflected up. **y = f(|x|):** throw away the left of the y-axis and copy the right side to it, as in a mirror.

## See it
f(x) = x² − 2x − 3:
```fig 130
view 60 6 300 126 -5 5 -5 6
axes
step 1
plot x^2-2*x-3 -2.1 4.1 blue thick
cap y = f(x)
step 2
plot x^2-2*x-3 -2.1 4.1 grey dash
plot abs(x^2-2*x-3) -2.1 4.1 red thick
cap y = **|f(x)|**: sharp corners at the roots, nothing below the axis
step 3
plot x^2-2*x-3 -2.1 4.1 grey dash
plot x^2-2*abs(x)-3 -4.1 4.1 green thick
cap y = **f(|x|)**: the same on both sides of the y-axis
```

## Equations and inequalities
find: solve modulus inequality by cases, critical values, reject solutions

Solve $|x^2-4|>3x$
1. Sketch both sides. See how many crossings there are.
2. f(x) = 3x: $x^2-3x-4=0$, x = 4 or −1
3. −f(x) = 3x: $x^2+3x-4=0$, x = 1 or −4
4. A modulus can't equal a negative number: 3x < 0 rules out −1 and −4
5. Critical values 1 and 4. From the sketch: **x < 1 or x > 4**
! Keeping all four values. Put each one back in, or read the sketch.

## Two moduli
find: |f(x)| = |g(x)|, square both sides

For $|f(x)|=|g(x)|$ solve f = g and f = −g. Or square both sides, which is allowed as both are ≥ 0.

## Go on
[Work one out](solve:Further: Inequality, |f(x)|)
[Inequalities](note:D8)
@ aqa
[Graph of 1/f(x)](note:D11)
@ all
