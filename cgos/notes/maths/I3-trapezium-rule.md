ref: aqa I3, edexcel 9.4
group: aqa I: Numerical methods, edexcel 9 Numerical methods
find: trapezium rule numerical integration strips ordinates over estimate under estimate approximate area trapezoidal trapezoid
find: use the trapezium rule with 4 strips, explain whether your answer is an overestimate or an underestimate, how could the estimate be improved

# Trapezium Rule

The area is about
**$$1/2*h(y_0+y_n+2(y_1+y_2+...+y_(n-1)))$$** given
$$h=(b-a)/n$$ given
n **strips** need **n + 1** values of y (ordinates). First + last + 2 × the rest.

```fig 112
view 14 8 160 92 0 4.4 0 4.4
poly 0.5 0 2 0 2 0.9 0.5 3.6 fill:blue blue
poly 2 0 3.5 0 3.5 0.514 2 0.9 fill:blue blue
plot 1.8/x 0.42 3.9 red thick
axes "" ""
view 190 8 336 92 0 4.4 0 4.4
poly 0.5 0 2 0 2 4 0.5 1.975 fill:blue blue
poly 2 0 3.5 0 3.5 1.975 2 4 fill:blue blue
plot 4-0.9*(x-2)^2 0.2 3.8 red thick
axes "" ""
view
text 90 103 "convex: too big" c bold
text 264 103 "concave: too small" c bold
```

## Worked example
find: worked example, table of values, 4 strips, 5 ordinates

> $∫_1^3 ln(x)*dx$ with 4 strips
1. The width of a strip:
$$h=(3-1)/4=0.5$$
2. The table:
| x | 1 | 1.5 | 2 | 2.5 | 3 |
|---|---|---|---|---|---|
| y | 0 | 0.4055 | 0.6931 | 0.9163 | 1.0986 |
3. The rest: 0.4055 + 0.6931 + 0.9163 = 2.0149
4. First + last + 2 × the rest:
$$1/2×0.5×(0+1.0986+2×2.0149)$$
5. = **1.28**
! 4 strips are 5 values. "5 ordinates" are 4 strips.
! Angles in **radians**.

## Too big or too small?
find: overestimate, underestimate, concave, convex, tops of the trapezia

- **Convex** (f'' > 0): the straight tops lie **above** the curve: **overestimate**.
- **Concave** (f'' < 0): they lie **below** it, an **underestimate**. Here ln x is concave, so 1.28 is too small. (Exact: $3ln(3)-2=1.296$.)
+ Give the reason: "the curve is concave, so the trapezia lie under it".

## Better, or between two bounds
find: improve the estimate, more strips, rectangles, upper and lower bound

- **More strips** (a smaller h) make it closer.
- **Rectangles** give two bounds: for a curve that goes up, the left heights make a sum that is too small, the right heights one that is too big. The area lies between.
Use it when f can't be integrated, or when there is only a table of values.

## Use it for a related integral
find: hence estimate, use your answer to estimate the integral of 3f(x)+2

> $∫_1^3 f(x)*dx≈1.28$. Find $∫_1^3 (3f(x)+2)*dx$.
The 2 is a rectangle, 2 wide:
$$≈3×1.28+2×2=7.84$$

## Go on
[Trapezium Rule](search:trapezium rule)
[Integral as a limit](note:H4)
[Percentage Error](solve:Percentage Error)
