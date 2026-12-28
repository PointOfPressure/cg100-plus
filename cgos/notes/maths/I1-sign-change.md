ref: aqa I1, edexcel 9.1
group: aqa I: Numerical methods, edexcel 9 Numerical methods
find: change of sign locate a root show that a root lies between numerical methods interval continuous fails discontinuity asymptote
find: show that the equation has a root between 1.3 and 1.4, explain why the change of sign method fails, show that the root is 1.328 correct to 3 decimal places

# Root by Sign Change

If f is **continuous** and f(a) and f(b) have **opposite signs**, there is a **root between a and b**.

> Show $x^3+2x-5=0$ has a root between 1.3 and 1.4
1. All on one side:
$$f(x)=x^3+2x-5$$
2. f(1.3) = −0.203 and f(1.4) = 0.544
3. "**Change of sign** and f is **continuous**, so there is a root between 1.3 and 1.4."
+ Both numbers, both signs, "change of sign", "continuous", and what follows from it.

## Right to 3 decimal places
find: correct to 3 decimal places, upper bound lower bound, suitable interval

Take the two bounds of the rounded number.
> Show the root is 1.328
- f(1.3275) = −0.0056
- f(1.3285) = 0.0017
A change of sign, so the root is **1.328 to 3 d.p.**
! f(1.327) and f(1.329) are too wide.

## When it goes wrong
find: failure of the change of sign method, asymptote, repeated root, two roots in the interval

```fig 122
view 12 8 112 88 0 4 -3 3
axes "" ""
plot 1/(x-2) 0.1 1.67 blue thick
plot 1/(x-2) 2.33 4 blue thick
line 2 -3 2 3 grey dash
dot 1 -1 3 red
dot 3 1 3 red
view 128 8 228 88 0 4 -1 4
axes "" ""
plot (x-2)^2 0.1 3.9 blue thick
dot 1 1 3 red
dot 3 1 3 red
view 244 8 344 88 0 4 -2 3
axes "" ""
plot 1.6*(x-1.4)*(x-2.6) 0.5 3.5 blue thick
dot 0.6 2.56 3 red
dot 3.4 2.56 3 red
view
text 62 98 "asymptote:" c
text 62 113 "change, no root" c
text 178 98 "touches:" c
text 178 113 "root, no change" c
text 294 98 "two roots:" c
text 294 113 "no change" c
```
- **An asymptote between a and b:** the sign changes, but f is **not continuous** and there is no root.
- **The curve only touches the axis:** a root with no change of sign.
- **An even number of roots:** the signs at the ends are the same.
"No change of sign" does **not** prove "no root".

## Go on
[Root: Sign Change, Iteration](solve:Root: Sign Change, Iteration)
[Iteration and Newton-Raphson](note:I2)
[Search: root](search:root)
