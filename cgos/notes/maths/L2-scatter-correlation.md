ref: aqa L2, edexcel S2.2
group: aqa L: Data presentation, edexcel S2 Data presentation
find: scatter diagram correlation regression line of best fit bivariate causation interpolation extrapolation product moment correlation coefficient pmcc r gradient intercept
find: describe the correlation, interpret the gradient, explain why the estimate is unreliable, does this show that causes, interpret the value of r

# Scatter Diagrams

```fig 100
view 10 8 80 70 0 10 0 10
axes "" ""
dot 1 1.5 2
dot 2 2.2 2
dot 3 3.4 2
dot 4 3.8 2
dot 5 5.4 2
dot 6 5.8 2
dot 7 7.4 2
dot 8 7.9 2
dot 9 9 2
view 98 8 168 70 0 10 0 10
axes "" ""
dot 1 8 2
dot 2 9 2
dot 3 5.4 2
dot 4 7.6 2
dot 5 4.4 2
dot 6 6 2
dot 7 2.6 2
dot 8 4.6 2
dot 9 2 2
view 186 8 256 70 0 10 0 10
axes "" ""
dot 1 5 2
dot 2 8 2
dot 3 2 2
dot 4 6 2
dot 5 9 2
dot 6 3 2
dot 7 7 2
dot 8 2.6 2
dot 9 6 2
view 274 8 344 70 0 10 0 10
axes "" ""
dot 1.4 1.6 2
dot 2.2 2.4 2
dot 1.8 3 2
dot 2.8 1.8 2
dot 3 3 2
dot 7 7.4 2
dot 7.8 8 2
dot 8.4 7 2
dot 7.4 8.6 2
dot 8.8 8.4 2
view
text 45 80 "strong" c
text 45 94 "positive" c
text 133 80 "weak" c
text 133 94 "negative" c
text 221 80 "none" c
text 309 80 "two groups" c
```
**r** (correlation coefficient) goes from **−1 to 1**. Near 1 or −1: the points lie close to a straight **line**. Near 0: no straight-line link.
! **Correlation does not mean that one causes the other.** A third thing may drive both, or it is chance.

## In words
find: interpret the correlation in context, what does r = 0.87 tell you

"There is a **strong positive** correlation: cars with a **larger mass** tend to have **higher CO₂**."
+ "Tends to", and both quantities by name. Strong, moderate or weak, and positive or negative.
! r = 0 can still be a curve. r says nothing about the gradient.
**Groups:** two clusters may be two kinds of thing (petrol and diesel). Inside each there may be no correlation.
**An outlier** pulls r and the line towards it.

## The line y = a + bx
find: interpret the gradient and the intercept, regression line in context, best fit

- **b, gradient:** "for each extra **1** (unit of x), y goes up by **b** (unit of y) **on average**".
- **a, intercept:** y when x is 0. Often it makes no sense: say so.

## Is the estimate reliable?
find: extrapolation, interpolation, outside the range of the data

- x **inside** the data, strong correlation: **interpolation**, reliable.
- x **outside** the data: **extrapolation**, unreliable. The pattern may not go on.
@ edexcel
## Predict with the line
find: explanatory variable, response variable, independent dependent, predict y, regression of y on x

- **Explanatory** (independent) variable: x. **Response** (dependent) variable: y, the one it may change.
- The line of y on x predicts **y from x**. Don't use it to find x from y.
- **A curve:** with $y=a*x^n$ or $y=k*b^x$, log y gives a straight line. See the note on logs.
[Straight lines from logs](note:F6)
@ all
## Go on
[Correlation Hypothesis Test](solve:Correlation Hypothesis Test)
[Search: correlation](search:correlation)
[Large data set](note:0.4)
