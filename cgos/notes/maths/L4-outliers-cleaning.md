ref: aqa L4, edexcel S2.4
group: aqa L: Data presentation, edexcel S2 Data presentation
find: outlier outliers anomaly cleaning data missing data errors 1.5 x iqr two standard deviations from the mean choose a diagram critique
find: show that is an outlier, determine whether there are any outliers, explain whether the value should be removed, state the effect on the mean and standard deviation

# Outliers, Cleaning Data

**Use the rule in the question.** The two usual ones:
- Below **$Q_1-1.5×"IQR"$** or above **$Q_3+1.5×"IQR"$**
- More than **2 (or 3) standard deviations** from the mean

## Show it
find: worked example, boundaries, limits for outliers

> Q₁ = 11, Q₃ = 24: is 45 an outlier?
1. IQR: $24-11=13$
2. $1.5×13=19.5$
3. Upper limit: $24+19.5=43.5$
4. 45 > 43.5, so **yes**. (Lower limit: $11-19.5=-8.5$.)
**Mean 5.4, SD 1.69, rule 2 SD:** $5.4±3.37$ is 2.03 to 8.77.
+ Work out the limit, **compare**, then say it.

## Leave it out?
find: should the outlier be removed, error or genuine value, justify

- A clear **mistake** or something impossible (age 230, mass 0 kg): remove or correct it.
- Real, only unusual (a very rich person): **keep** it.
+ Give the reason from the story, not "because it is an outlier".

## What happens without it
find: effect of removing on mean, median, standard deviation

Leave out a value that is very **high**: the mean goes **down**, the standard deviation goes **down**, median and IQR change little.
Leave out one equal to the mean: the mean stays, the SD goes **up** a little.

## Clean the data
find: clean, missing values, n/a, tr, duplicates, units, what to do before calculating

- Take out or mend mistakes, duplicates and wrong units.
- Gaps: leave those rows out, and **say how many**. A gap is not a 0.
- Codes are not numbers: no mean of a code.

## Which diagram fits?
find: suitable diagram, critique a diagram, misleading scale, give a reason

| Data | Diagram |
|---|---|
| one continuous quantity | histogram |
| compare two sets | two boxplots, one scale |
| median, "how many under" | cumulative frequency |
| two quantities, paired | scatter diagram |
**Criticise:** an axis that doesn't start at 0, no labels, unequal classes with heights as frequencies.

## Go on
[Mean, SD, Outliers, Compare](solve:Mean, SD, Outliers, Compare)
[Mean, standard deviation](note:L3)
[Large data set](note:0.4)
