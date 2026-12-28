ref: aqa L3, edexcel S2.3
group: aqa L: Data presentation, edexcel S2 Data presentation
find: averages and spread median mode range interquartile range variance standard deviation quartiles sigma x sum of x squared averages measures of spread central tendency grouped data midpoints
find: calculate an estimate of the mean, show that the standard deviation is, find the mean of the combined, why is it only an estimate

# Mean, Standard Deviation

$$bar(x)=(∑x)/n$$ learn
$$σ=sqrt((∑x^2)/n-bar(x)^2)$$ given
**Variance** is $σ^2$, the "mean of the squares − square of the mean".
With frequencies: $(∑f*x)/(∑f)$ for the mean, $(∑f*x^2)/(∑f)$ for the mean of the squares.
On the calculator: Statistics, enter the list, 1-Variable: $bar(x)$, Σx, Σx² and **σx**.

## From totals
find: summary statistics, given sum x and sum x^2, sum of (x - mean)^2

> n = 10, Σx = 54, Σx² = 320
1. Mean: **$54/10=5.4$**
2. Variance: $320/10-5.4^2=2.84$
3. The root: **$σ=√2.84=1.69$**
**Given** $∑(x-bar(x))^2$**:** divide by n, then take the root.
! The root comes last. Variance and standard deviation are not the same.
sₓ on the calculator divides by n − 1 and is a little larger. σ is the formula above: use it unless the question says otherwise.

## Quartiles
find: median of a list, lower quartile upper quartile, position (n+1)/4, IQR

**3, 5, 6, 8, 9, 11, 14** (in order, n = 7)
Q₁ is at $1/4*(n+1)=2$: the 2nd, 5
The median is at $1/2*(n+1)=4$: the 4th, 8
Q₃ is at $3/4*(n+1)=6$: the 6th, 11
**IQR** = 11 − 5 = **6**

## Grouped data
find: estimate of the mean from a grouped frequency table, midpoints, modal class

| Time t | 0 ≤ t < 10 | 10 ≤ t < 20 | 20 ≤ t < 40 |
|---|---|---|---|
| f | 6 | 10 | 4 |
| midpoint | 5 | 15 | 30 |
Mean ≈ each midpoint times its f, added, ÷ the total of f:
**$$(6×5+10×15+4×30)/20=300/20=15$$**
+ "Only an estimate, because the exact values are not known: every value is taken as its class's **midpoint**."

## Which one to use
find: which average is best, why use the median, affected by outliers

| | Good | But |
|---|---|---|
| mean, σ | use every value | pulled by outliers |
| median, IQR | not changed by outliers | leave values out |
| mode | works for words | there may be none, or many |
Skewed data or outliers: **median and IQR**.

## Put sets together, change a value
find: combined mean, a new value is added, remove a value, mean of two groups

Go back to **totals**. The 10 values above and an 11th, 12:
$$∑x=54+12=66$$
$$"mean"=66/11=6$$
Add the Σx² in the same way, never the σ's.
@ edexcel
## Coding
find: coded data, y = (x - a)/b, effect of coding on mean and standard deviation

**$$y=(x-a)/b$$**
$$"mean of x"=b×"mean of y"+a$$
**$$"SD of x"=b×"SD of y"$$**
Adding or taking away doesn't change the spread.

## Median from a grouped table
find: linear interpolation, percentile, interpercentile range, estimate the median, Sxx

**$$"lower end"+"how far into the class"/"its frequency"×"width"$$**
The table above: n = 20, so the 10th value. 6 come before, 4 to go:
**$$10+4/10×10=14$$**
Percentiles the same way: the 90th is value number 0.9n. **10th to 90th interpercentile range** = $P_90-P_10$.
$$S_"xx"=∑x^2-(∑x)^2/n$$
$$σ=sqrt(S_"xx"/n)$$
@ all
## Go on
[Mean, SD, Outliers, Compare](solve:Mean, SD, Outliers, Compare)
[Outliers and cleaning](note:L4)
[Histograms and boxplots](note:L1)
