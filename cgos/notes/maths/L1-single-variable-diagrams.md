ref: aqa L1, edexcel S2.1
group: aqa L: Data presentation, edexcel S2 Data presentation
find: box plot boxplot box and whisker histogram frequency density cumulative frequency skew skewness distribution shape compare interpret diagrams
find: estimate the number of, use the histogram, compare the two distributions, find the interquartile range from the diagram, describe the skew

# Histograms and Boxplots

**Histogram: the area is the frequency.**
$$"frequency density"="frequency"/"class width"$$ learn
**Boxplot:** least, Q₁, median, Q₃, greatest. A cross is an outlier. The box is the middle half.
**Cumulative frequency:** read the median at $n/2$, Q₁ at $n/4$, Q₃ at $(3n)/4$.

```fig 118
line 20 48 53 48
box 53 34 60 28
line 76 34 76 62
line 113 48 160 48
line 20 40 20 56
line 160 40 160 56
text 20 68 "4" c
text 53 74 "Q₁ 11" c
text 76 24 "median 16" c
text 113 74 "Q₃ 24" c
text 160 68 "34" c
text 211 48 "×" c red
text 208 30 "outlier" c red
text 211 68 "45" c red
view 242 14 354 88 0 40 0 6
axes "" "density"
poly 5 0 10 0 10 2.4 5 2.4 fill:blue blue
poly 10 0 15 0 15 5 10 5 fill:blue blue
poly 15 0 25 0 25 3 15 3 fill:blue blue
poly 25 0 40 0 40 1 25 1 fill:blue blue
tick x 10 "10"
tick x 25 "25"
tick x 40 "40"
view
text 90 104 "boxplot" c bold
text 298 112 "histogram" c bold
```

## Histogram: worked example
find: frequency from histogram, part of a class, area under the bar, estimate the number between

The histogram above: density 3 for 15 ≤ x < 25.
- **Frequency:** $3×10=30$
- **How many from 20 to 32?** **$5×3+7×1=22$**, an estimate: it takes the class as evenly spread.
! The height is **not** the frequency. Bars of different widths need the area.
+ "Why frequency density?" Because the classes have **different widths**.
When the vertical scale is missing: find what one square stands for from a bar you know.
**Classes like 10–14, 15–19 (rounded to whole numbers)** go from 9.5 to 14.5: width 5. **Ages** 15–24 go from 15 to 25, because you are 24 until your birthday: width 10.

## Skew
find: positive skew negative skew symmetrical, mean greater than median, Q3 - Q2 > Q2 - Q1

```fig 96
view 10 8 110 66 0 10 0 5
curve 0.3 0 1.5 2.6 2.6 4.4 4 3 6 1.2 9.6 0.1 blue thick
line 0 0 10 0
view 130 8 230 66 0 10 0 5
curve 0.3 0.1 2.4 1 5 4.4 7.6 1 9.7 0.1 blue thick
line 0 0 10 0
view 250 8 350 66 0 10 0 5
curve 0.4 0.1 4 1.2 6 3 7.4 4.4 8.5 2.6 9.7 0 blue thick
line 0 0 10 0
view
text 60 76 "positive skew" c bold
text 180 76 "symmetrical" c bold
text 300 76 "negative skew" c bold
text 60 90 "tail to the right" c
text 300 90 "tail to the left" c
```
- Positive: $Q_3-Q_2>Q_2-Q_1$, mean > median.
- Negative: $Q_3-Q_2<Q_2-Q_1$, mean < median.
Boxplot above: $24-16=8$ and $16-11=5$. 8 > 5, so **positive skew**.

## Compare two sets
find: compare the distributions, 2 marks, average and spread, in context

1. One **average** (median): "On average the boys were slower: median 16 s against 14 s."
2. One **spread** (IQR): "The boys' times varied more: IQR 13 s against 8 s."
+ Numbers, and what they mean **in the story**. Never only "the median is higher".
@ edexcel
## Draw them
find: draw a box plot, draw a histogram, frequency polygon, cumulative frequency curve

- **Boxplot:** a scale, the box from Q₁ to Q₃, a line at the median, whiskers to the last value that is **not** an outlier (or to the outlier limit), crosses for outliers.
- **Histogram:** work out width and density for each class first. No gaps.
- **Frequency polygon:** plot the frequency (or density) at each class's **midpoint** and join with straight lines.
- **Cumulative frequency:** plot at the **upper end** of each class, start at 0.
@ all
## Go on
[Mean, standard deviation](note:L3)
[Outliers and cleaning](note:L4)
[Search: histogram](search:histogram)
