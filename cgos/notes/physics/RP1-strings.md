ref: RP1
group: Required practicals
find: required practical 1, RP1, practicals, stationary waves on a string, first harmonic, frequency, tension, mass per unit length, vibration generator, signal generator, standing wave

# Strings Practical

Find how the **first harmonic** frequency of a string depends on length, tension and mass per unit length.
$$f=1/(2l)*sqrt(T/μ)$$ given

+ measure **l** from the vibration generator to the **bridge**: the part that vibrates

## Method
find: apparatus, diagram, vibration generator pulley bridge
```fig 122
line 10 104 350 104 thick
box 18 62 72 42 "generator"
line 54 62 54 46 thick
poly 240 104 262 104 251 47 fill:grey
circle 314 56 9
line 314 65 314 104
line 54 46 251 46 thick
line 251 46 314 46 thick
curve 54 46 100 30 152 24 204 30 251 46 blue
curve 54 46 100 62 152 68 204 62 251 46 blue dash
line 323 56 323 76
box 311 76 24 18 "m"
both 54 12 251 12 red
text 152 4 "l" c red
label 176 86 246 80 "bridge" r
text 338 34 "pulley" r
```
1. Fix a string to a vibration generator, pass it over a bridge and a pulley, and hang masses on the end.
2. Move the bridge to set the length l.
3. Raise the signal generator frequency until there is **one loop** with the largest amplitude.
4. Record f, then repeat for other lengths.
5. Change the tension with the masses, or use another string.

## Graph
find: what to plot, gradient
| Plot | Gradient |
|---|---|
| $f*" against "*1/l$ | $1/2*sqrt(T/μ)$ |
| f² against T | $1/(4l^2*μ)$ |

T = mg, with the mass of the holder too. Find μ by weighing a long length and dividing mass by length.

## Accuracy
find: uncertainty, resonance
+ approach the resonance from **above and below** and take the mean
+ use a longer string to reduce the percentage uncertainty in l
! measuring l as the whole string, or to the pulley. It ends at the bridge

## Safety
- wear goggles in case the string snaps, and keep feet away from under the masses

## Go on
[The topic, in detail](note:3.3.1.3b)
[Stationary waves: put numbers in](form:Stationary Waves)
