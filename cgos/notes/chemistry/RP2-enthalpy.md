ref: RP2
group: Required practicals
find: required practical 2, RP2, practicals, calorimetry, calorimeter, enthalpy change, energetics, temperature change, polystyrene cup, cooling curve

# Enthalpy Practical

Measure a **temperature change** in a polystyrene cup. Then:
$$q=mcΔT$$ learn
+ **extrapolate** the graph to the time of mixing to allow for heat loss

## Method
1. Put a measured volume of solution in a **polystyrene cup** with a lid, standing in a beaker.
2. Record the temperature every minute for 3 minutes.
3. At minute 4 add the other reagent and stir. Do not record.
4. Record every minute from 5 to at least 10. Keep stirring.
5. Plot temperature against time. Extend both lines to minute 4 and read **ΔT** there.

## The graph
find: extrapolate, why is the temperature not read at minute 4, line of best fit before and after

```fig 128
view 40 10 320 104 0 10 18 30
axes "time / min" "T / °C"
tick x 4 "4"
tick x 2 "2"
tick x 6 "6"
tick y 20 "20"
line 0 20 3 20 thick blue
line 3 20 4 20 dash blue
line 5 27.6 10 25.6 thick red
line 4 28 5 27.6 dash red
line 4 18 4 28 dash grey
dot 0 20 3 blue
dot 1 20 3 blue
dot 2 20 3 blue
dot 3 20 3 blue
dot 5 27.6 3 red
dot 6 27.2 3 red
dot 7 26.8 3 red
dot 8 26.4 3 red
dot 9 26 3 red
dot 10 25.6 3 red
both 4 20 4 28
text 3.7 24 "ΔT" r bold
```
The dashed parts are extended. ΔT is the gap between the two lines at minute 4.

## Calculate
find: work out the enthalpy change, kj mol-1
1. Heat, in J:
$$q=mcΔT$$
2. For one mole, in kJ mol⁻¹:
$$ΔH=-q/(1000n)$$
- m is the mass of the **water or solution**: 1 cm³ counts as 1 g. The solid's mass is not added.
- c = 4.18 J g⁻¹ K⁻¹
- n is the moles of the reagent **not** in excess
! leaving out the minus sign when the temperature rises

## Errors
find: heat loss, assumptions, why is the value less exothermic
- heat lost to the surroundings, or taken by the cup
- the solution is taken to have the density and specific heat capacity of water
+ better insulation and a lid reduce heat loss

## Safety
- wear goggles: the solutions can irritate the eyes, and a metal powder must not be breathed in

## Go on
[The topic, in detail](note:3.1.4.2)
[Calorimetry: put numbers in](form:Calorimetry q=mcΔT)
