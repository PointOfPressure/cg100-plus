ref: aqa MC4, edexcel FM1 3.1, ocr 6.02g, mei Mh1
group: Mechanics: Work, Energy and Power, edexcel FM1: Elastic Strings, Springs
option: Mechanics, edexcel FM1
find: mei Mh2 Mh3 Mh4 Mh5 Mh6 Mh7 Mh8
find: Hooke's law elastic string spring modulus of elasticity stiffness extension natural length elastic potential energy EPE aqa MC5 MC6 edexcel FM1 3.2 ocr 6.02h work done by a variable force
find: find the greatest extension of the string, find the speed when the string becomes slack

# Elastic Strings, Springs

$$T=(λ*x)/l$$ learn
$$EPE=(λ*x^2)/(2l)$$ learn
λ is the **modulus of elasticity** (N), l the natural length, x the extension. With stiffness $k=λ/l$: T = kx and $EPE=1/2*k*x^2$.

## Where the energy comes from
find: derive the elastic potential energy, work done by a variable force integral F dx

Work of a changing force = $∫F*dx$, the area under the line:
$$∫_0^x (λx)/l*dx$$
**$$=(λx^2)/(2l)$$**
```fig 92
view 40 6 260 84 -0.1 2.3 -0.2 2.3
axes "x" "T"
plot x 0 2 blue thick fill:blue
text 1.25 0.5 "EPE" c
```

## Hanging at rest
find: equilibrium extension

0.5 kg, natural length 1.2 m, λ = 60 N:
1. Tension = weight: $(60e)/1.2=0.5×9.8$
2. 50e = 4.9, e = **0.098 m**

## Greatest extension
find: dropped from the fixed end, lowest point, bungee jump

The same mass is dropped from rest at the fixed end O.
1. At the lowest point v = 0
2. PE lost = EPE gained:
$$0.5×9.8×(1.2+x)=(60x^2)/2.4$$
3. $25x^2-4.9x-5.88=0$
4. x = 0.593, so it falls **1.79 m**
+ Only the **positive** root.
! Using T = mg at the lowest point. There it is not in equilibrium: it is pulled back up.
+ The **greatest speed** is where T = mg: the acceleration is 0.

## String or spring?
| | String | Spring |
|---|---|---|
| stretched | pulls | pulls |
| shorter than l | slack: T = 0, no energy | pushes: same formulas |

## When is Hooke's law wrong?
find: limitation of hookes law elastic limit

When it is stretched too far: tension is then no longer in proportion to the extension. Real strings also have some mass.

## With friction or on a slope
EPE + KE + PE at the start − work against friction = the same at the end.

## Go on
[Work one out](solve:Further: Springs, Elastic Strings)
[Oscillating on a spring](note:I7)
[Energy](note:MC1)
