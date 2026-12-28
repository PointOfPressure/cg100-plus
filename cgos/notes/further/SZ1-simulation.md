ref: mei SZ1
boards: mei
group: Statistics: Simulation, Normal Plots
option: mei Statistics
find: mei SR31 SZ2
find: simulation spreadsheet random numbers estimate a probability number of trials normal probability plot is the data normal p-value mei SZ2 SR30 SR31
find: use the simulation output to estimate the probability, how could the estimate be improved, interpret the normal probability plot

# Simulation, Normal Plots

**Simulation:** let a spreadsheet play the situation many times. Estimate of P = times it happened ÷ number of plays.
+ More plays, better estimate: "increase the number of trials", say by copying down more rows.
Error of the estimate about $√((p(1-p))/N)$: 4 times the plays, half the error.

## Read a spreadsheet
find: what does the formula in the cell do, RAND, RANDBETWEEN

| Formula | Gives |
|---|---|
| RAND() | uniform from 0 to 1 |
| RANDBETWEEN(1, 6) | a die |
| NORM.INV(RAND(), 50, 4) | N(50, 4²) |
| COUNTIF(A1:A100, ">10") | how many are above 10 |

A row is one play. 37 of 500 rows above 10: P ≈ 0.074.

## Normal probability plot
find: normal probability plot straight line, p-value above 0.05

- Points close to a **straight line**: a normal distribution is reasonable.
- A clear curve, or ends that bend away: it isn't.
- With a p-value: **large** p, no evidence against normal. Small p (< 0.05): not normal.
- A straight line here isn't correlation.

## Kolmogorov-Smirnov
find: kolmogorov smirnov test normal distribution software output p-value

A test of the same question, done by software. **H₀: a Normal distribution fits the data.**
- p-value small (below the level): reject H₀, a Normal model isn't suitable.
- p-value large: no evidence against a Normal model.
! A small p "shows that it is Normal". It is the other way round.

## What then?
| Data | Test of the centre |
|---|---|
| normal | t |
| not normal, n large | z (central limit theorem) |
| not normal, small, symmetric | Wilcoxon |

## Go on
[Work one out](solve:Further: Simulation, Estimate P)
[Wilcoxon](note:5.07a)
[Central limit theorem](note:FS1 5.1)
