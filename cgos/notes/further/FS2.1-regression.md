ref: edexcel FS2 1.1, ocr 5.09a, mei Sb11
boards: edexcel ocr mei
group: Statistics: Correlation, Regression, edexcel FS2: Regression, Correlation
option: edexcel FS2, ocr Statistics, mei Statistics
find: mei Sb12 Sb13 Sb14 Sb15
find: least squares regression line y on x residual residuals residual sum of squares RSS Sxy Sxx coding interpolation extrapolation edexcel FS2 1.2 ocr 5.09b 5.09c 5.09d 5.09e mei Sb12 Sb13 Sb14 Sb15
find: find the equation of the regression line, interpret the value of b, comment on the reliability of the estimate, calculate the residual

# Regression Line

y on x: **y = a + bx**, the line with the smallest sum of (residual)².
$$b=S_(xy)/S_(xx)$$
$$a=bar(y)-b*bar(x)$$
$$S_(xy)=∑xy-(∑x*∑y)/n$$
$$S_(xx)=∑x^2-(∑x)^2/n$$
The line passes through the point of the means.

## See it
```fig 118
view 40 6 230 104 0 6 0 10
axes "x" "y"
line 0.4 0.58 5.8 9.76 blue thick
line 1 2 1 1.6 red thick
line 2 3 2 3.3 red thick
line 4 6 4 6.7 red thick
line 5 9 5 8.4 red thick
dot 1 2 3
dot 2 3 3
dot 3 5 3
dot 4 6 3
dot 5 9 3
view
text 244 24 "y = 1.7x − 0.1" blue
text 244 44 "red: residuals" red
text 244 64 "y − (a + bx)"
text 244 84 "They add up to 0"
```
x: 1, 2, 3, 4, 5, y: 2, 3, 5, 6, 9.
1. Means 3 and 5
2. $S_(xx)=55-15^2/5=10$
3. $S_(xy)=92-(15×25)/5=17$
4. $b=17/10$ = **1.7**
5. a = 5 − 1.7 × 3 = **−0.1**

## Say what a and b mean
find: interpret the gradient, interpret the intercept in context

b: "for each extra … (unit of x), y goes up by b … **on average**". a: the y when x = 0, if that makes sense there.

## Estimates
find: interpolation extrapolation reliable

- Inside the data: **interpolation**, fairly reliable if |r| is large.
- Outside: **extrapolation**, not reliable: the pattern may change.
- y on x is for estimating **y** from x.
@ mei
- To estimate x from y use the line **x on y**: gradient $S_(xy)/S_(yy)$, also through the means. Only if both variables are random. The closer r is to ±1, the closer the two lines.
@ all

## Residuals
find: residual sum of squares outlier linear model suitable pattern

Residual = observed y − y on the line. Scattered around 0: a line fits. A **curve** in them: it doesn't. One very large: a possible outlier.
@ edexcel
$$RSS=S_(yy)-(S_(xy))^2/S_(xx)$$
Here
$$RSS=30-17^2/10$$
**$$=1.1$$**
+ Check with the residuals: $0.4^2+0.3^2+0^2+0.7^2+0.6^2=1.1$
Smaller RSS, better fit: compare only for the same y data.
$$RSS=S_(yy)*(1-r^2)$$
@ all

## Coding
find: coded data u = (x - a)/b regression line

Find the line in the coded letters, then put the codes in and make y the subject.
x = 10u + 50 and y = 3 + 2u:
1. $u=(x-50)/10$
2. $y=3+2*(x-50)/10$
3. **y = 0.2x − 7**
! Only changing the numbers a and b by feeling.

## Go on
[Work one out](solve:Further: r and Regression Line)
[RSS](solve:Further: RSS, Line from Sxx)
[Estimate](solve:Further: Estimate from a Line)
[Correlation](note:FS2 3.1)
