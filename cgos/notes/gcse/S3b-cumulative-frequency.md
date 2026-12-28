ref: S3b
group: S: Statistics
find: cumulative frequency graph curve median quartiles interquartile range grouped data running total
find: draw a cumulative frequency graph, use your graph to find an estimate for the median, how many scored more than, estimate the interquartile range

# Cumulative Frequency

A running total. Plot at the **top end** of each group.
| Mark m | f | Up to | Total |
|---|---|---|---|
| 0 < m ≤ 20 | 6 | 20 | 6 |
| 20 < m ≤ 40 | 20 | 40 | 26 |
| 40 < m ≤ 60 | 34 | 60 | 60 |
| 60 < m ≤ 80 | 16 | 80 | 76 |
| 80 < m ≤ 100 | 4 | 100 | 80 |

```fig 142
view 46 6 236 120 0 105 0 86
axes "mark" "c.f."
curve 0 0 20 6 40 26 60 60 80 76 100 80 blue thick
line 0 20 35.5 20 35.5 0 green dash
line 0 40 48 40 48 0 red dash
line 0 60 60 60 60 0 green dash
tick y 20 "20"
tick y 40 "40"
tick y 60 "60"
tick y 80 "80"
tick x 20 "20"
tick x 48 "48"
tick x 80 "80"
view
text 248 24 "Q3: at 60, 60 marks" green
text 248 46 "median: at 40, 48" red
text 248 68 "Q1: at 20, 35.5" green
text 248 92 "IQR = 60 − 35.5" bold
text 248 110 "= 24.5" bold
```
80 people: median at **40**, quartiles at **20** and **60**. Then read **down**.
! Giving 40 as the median. That is the place on the side.
! Plotting at the middle of the groups.

## More than ...
find: how many people got more than 70

Read up from 70: about 69. More than 70: 80 − 69 = **11**.
"The top 10% get a prize": 8 people, so read across at 72.
+ Draw the lines on the graph: they are the method.

## Compare two graphs
Compare the medians, and the interquartile ranges, in words of the question.
[Box plots, comparing](note:S4c)

## Go on
[Cumulative Frequency](form:Cumulative Frequency)
[Histograms](note:S3)
