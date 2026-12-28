ref: aqa R5, edexcel M8.5
group: aqa R: Forces and Newton's laws, edexcel M8 Forces and Newton's laws
find: resolve forces components resultant equilibrium two strings triangle of forces magnitude and direction of the resultant three forces variable force f = m dv/dt
find: find the magnitude and direction of the resultant, the particle is in equilibrium find P and theta, find the tension in each string

# Resultants, Equilibrium

A force P at angle θ: **$P*cos(θ)$** beside the angle, **$P*sin(θ)$** opposite it.
**Resultant:** add all across = X, add all up = Y.
**$$"size"=sqrt(X^2+Y^2)$$**
$$tan(θ)=Y/X$$
**Equilibrium:** **X = 0 and Y = 0**.

```fig 112
arrow 30 92 150 92 grey dash
arrow 30 92 30 22 grey dash
arrow 30 92 140 28 blue thick
line 140 28 140 92 red dash
line 30 28 140 28 red dash
arc 30 92 34 0 30
text 74 80 "θ"
text 72 52 "P" bold blue
text 86 102 "P cos θ" c red bold
text 146 60 "P sin θ" red bold
text 210 26 "cos: next to the angle"
text 210 44 "sin: opposite the angle"
```

## Two forces
find: resultant of two forces, worked example

> 6 N to the right and 10 N at 30° above it
1. Across: $X=6+10cos(30°)=14.66$
2. Up: $Y=10sin(30°)=5$
3. Size: **$sqrt(14.66^2+5^2)=15.5$** N
4. Angle: **$tan^(-1)(5/14.66)=18.8°$** above the 6 N
**In i and j:** add the parts. "In equilibrium with a third force" means the third is **minus** the sum of the others.

## Bearings
find: bearing of the resultant, acts due east, force on a bearing of 310

i is east, j is north. A bearing goes **clockwise from north**. A force P on the bearing β is
**$$P*sin(β)*vec(i)+P*cos(β)*vec(j)$$**
> 8 N on 300°
1. East: $8sin(300°)=-6.93$
2. North: $8cos(300°)=4$
3. So $-6.93vec(i)+4vec(j)$
The force that **balances** a resultant has the same size, bearing ± 180°.

## Hung on two strings
find: two strings, tensions, weight suspended, equilibrium

> 2 kg on two strings at 30° and 60° to the horizontal
1. Across: $S*cos(60°)=T*cos(30°)$, so $S=1.732T$
2. Up: $T*sin(30°)+S*sin(60°)=2g$
3. Put S in: $0.5T+1.5T=19.6$
4. **T = 9.8 N, S = 17.0 N**
@ aqa
To 2 s.f., because of g = 9.8: 9.8 N and 17 N.
@ all
+ Write one equation for each direction, with "=" between the two sides.

## A force that changes
find: variable force, F depends on t, dv/dt, integrate acceleration, resistance proportional to speed, resistance depends on the velocity v

**$$F=m*dv/dt$$**
> 2 kg with F = 6t N, from rest
1. Divide by 2: $dv/dt=3t$
2. Integrate: $v=1.5t^2$
3. After 4 s: $1.5×4^2=24$ m s⁻¹
**It depends on v**, such as a resistance 4v: $2*dv/dt=-4v$. Separate v and t.
[Differential equations](note:H7)
! suvat doesn't work here.

## Go on
[Hanging from Two Strings](solve:Hanging from Two Strings)
[Forces as Vectors: F=ma](solve:Forces as Vectors: F=ma)
[Variable acceleration](note:Q4)
