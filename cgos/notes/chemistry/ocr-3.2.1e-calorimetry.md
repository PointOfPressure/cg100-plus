ref: ocr 3.2.1e
group: ocr Enthalpy changes
boards: ocr
find: q = mcΔT, enthalpy change of combustion by experiment spirit burner, enthalpy change of neutralisation, enthalpy change of solution, cooling curve extrapolate, heat loss, polystyrene cup, determine enthalpy changes directly, PAG 3

# Measuring Enthalpy

$$q=mcΔT$$ learn
$$ΔH=-q/n$$ learn
- **m**: mass of the **water or solution**, in g. **c** = 4.18 J g⁻¹ K⁻¹, on the Data Sheet.
- q is in **J**: ÷ 1000 for kJ. **n**: moles that reacted.
- It got **warmer**: ΔH is **negative**.

## Combustion
find: calculate the enthalpy change of combustion from a spirit burner experiment, why is the value less exothermic than the data book

**0.80 g of methanol heats 150 g of water by 19.5 °C.**
1. The heat: 150 × 4.18 × 19.5 = 12 227 J = 12.2 kJ
2. Moles of CH₃OH:
$$0.80/32.0=0.0250" mol"$$
3. For one mole:
$$ΔH=-12.227/0.0250=-489" kJ mol⁻¹"$$
The data book says −726. **Why so different?**
+ heat goes to the air, the beaker and the burner
+ **incomplete** combustion: soot, CO
+ methanol **evaporates** from the wick after weighing
+ conditions aren't standard
Better: a lid, draught screens, a copper can, a cap for the burner.

## Neutralisation
find: calculate the enthalpy change of neutralisation, definition enthalpy change of neutralisation, why do strong acids all give about -57

Enthalpy change of neutralisation :: the enthalpy change when an acid and a base react to form **one mole of water**, under standard conditions
**50.0 cm³ of 1.00 mol dm⁻³ HCl and 50.0 cm³ of 1.00 mol dm⁻³ NaOH: 6.7 °C warmer.**
1. m is **both** volumes: 100 g. q = 100 × 4.18 × 6.7 = 2801 J
2. Water made: 1.00 × 0.0500 = 0.0500 mol
3. For one mole:
$$ΔH=-2.801/0.0500=-56" kJ mol⁻¹"$$
+ All strong acids with strong alkalis give nearly the **same**: the reaction is always H⁺ + OH⁻ → H₂O.
! One volume only for m. Or 273 added to a temperature **change**.

## In a cup: the cooling curve
find: how to correct for heat loss with a cooling curve, extrapolate the temperature time graph, method for a displacement reaction

1. Pipette the solution into a **polystyrene cup** in a beaker. Read the temperature each minute for 3 minutes.
2. At minute **4** add the solid in **excess** and stir. No reading.
3. Read each minute until minute 12.

```fig 150
view 44 10 300 112 0 12 18 32
axes "time / min" "°C"
tick x 4 "4"
tick y 20 "20"
tick y 30 "30"
plot 20 0 3 blue thick
plot 20 3 4 blue dash
plot 30-0.4*(x-4) 4 6 red dash
plot 30-0.4*(x-4) 6 12 red thick
line 4 20 4 30 green thick
text 4.3 24 "ΔT" l green
cap Carry the cooling line back to the moment of mixing.
```
+ The line back to minute 4 allows for the **heat lost** while it reacted.

## Go on
[Hess's law](note:3.1.4.3)
[Definitions](note:3.1.4.1)
