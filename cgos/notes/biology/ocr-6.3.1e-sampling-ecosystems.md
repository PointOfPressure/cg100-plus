ref: ocr 6.3.1e
group: ocr Ecosystems
boards: ocr
find: how are the distribution and abundance of organisms measured, quadrat line transect belt transect, percentage cover, abundance estimate, sampling in an ecosystem, distribution, kite diagram

# Measuring an Ecosystem

Distribution :: **where** the organisms are
Abundance :: **how many** there are

## Quadrats: how many?
find: how to estimate the abundance of a plant with quadrats, random coordinates, running mean

1. Lay two **tapes** at right angles: a grid.
2. Get coordinates from **random numbers**: no bias.
3. Count in each quadrat, or estimate **percentage cover** if single plants can't be told apart.
4. Take many, until the **running mean** hardly changes.
$$"number"="mean per m²"×"area"$$ learn
**25 quadrats of 0.5 m² hold 60 plants; the field is 900 m²:**
1. In one quadrat:
$$60/25=2.4$$
2. In one square metre:
$$2.4/0.5=4.8$$
3. In the field:
$$4.8×900=4320$$

## Transects: where?
find: when is a transect used, difference between line transect and belt transect, interrupted belt transect

Where something **changes along a line**: up a shore, over dunes, from wood to field.

```fig 132
line 20 92 340 32 thick
line 20 98 340 38 dash red
box 34 76 26 20 blue thick
box 114 61 26 20 blue thick
box 194 46 26 20 blue thick
box 274 31 26 20 blue thick
text 20 120 "sea" l grey
text 340 64 "land" r grey
text 150 106 "quadrats at equal distances" c blue
text 30 20 "tape" l red
line 46 28 74 84 red
```
| Kind | You record |
|---|---|
| **Line** transect | what **touches** the tape |
| **Belt** transect | what is in **quadrats** next to each other |
| **Interrupted** belt | quadrats at **equal distances**: quicker for a long line |

+ At each place measure the **abiotic** factors too: light, pH, soil water, temperature, wind.
+ Repeat with more lines and take a mean.
+ To see if the numbers go with a factor: **Spearman's rank**. It shows a **correlation**, not a cause.

## Animals
find: how to sample animals in an ecosystem, mark release recapture

Nets, pitfall traps, or light traps for moths. To estimate a population of moving animals: catch, **mark**, release, catch again.
$$"number"="first catch"×"second catch"/"marked in the second"$$
**40 marked; the second catch is 50, 8 of them marked:**
$$40×50/8=250$$
+ It holds only if they **mix**, none come or go, and the marks do no harm.

## Go on
[Measuring biodiversity](note:4.2.1b)
[Succession](note:3.7.4c)
[Which test](note:0.3)
