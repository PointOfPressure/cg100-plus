ref: aqa Q3, edexcel M7.3
group: aqa Q: Kinematics, edexcel M7 Kinematics
find: suvat constant acceleration equations of motion v = u + at s = ut + 1/2 at^2 v^2 = u^2 + 2as free fall vertical motion under gravity derive
find: stopping distance, find the time taken to reach the ground, find the greatest height, a ball is thrown vertically upwards, find the speed when it hits, derive the formula

# Constant Acceleration

| Formula | Without |
|---|---|
| $v=u+a*t$ | s |
| $s=u*t+1/2*a*t^2$ | v |
| $s=v*t-1/2*a*t^2$ | u |
| $s=1/2*(u+v)*t$ | a |
| $v^2=u^2+2a*s$ | t |
All five are given. s displacement, u first velocity, v last velocity, a acceleration, t time.
1. Write s, u, v, a, t with what you know and "?" for what you want.
2. Take the formula **without** the letter you neither know nor want.
! Only for a **constant** acceleration. Else use calculus.

## Up and down
find: thrown upwards, g = 9.8, negative displacement, hits the ground, greatest height

> A ball is thrown up at 14.7 m s⁻¹ from 19.6 m above the ground. When does it land? How fast? (g = 9.8)
1. **Up is positive:** u = 14.7, a = **−9.8**, s = **−19.6**
2. No v, so take $s=u*t+1/2*a*t^2$:
$$-19.6=14.7t-4.9t^2$$
3. Divide by 4.9, all to one side:
$$t^2-3t-4=0$$
4. $(t-4)(t+1)=0$, so t = 4 or −1. **t = 4 s**
5. How fast: $v=14.7-9.8×4=-24.5$, so **24.5 m s⁻¹** downwards
**Greatest height:** v = 0 there, so $v^2=u^2+2a*s$ gives
$$0=14.7^2-19.6s$$
s = 11.0 m above the start.
@ aqa
With g = 9.8 write the last answer to 2 s.f.: 25 m s⁻¹, 11 m.
@ all
! One direction is positive for s, u, v **and** a. Mixing them is the usual mistake.
At the top v = 0, but a is still 9.8 downwards.

## In two stages
find: two part journey, accelerates then constant speed, overtakes, meet

The **last v** of stage 1 is the **u** of stage 2. For two things that meet: write s for each at the same time t (or t − 2 if one starts 2 s later) and set them equal.

## Is the model any good?
find: explain why the model becomes invalid, limitation of constant acceleration

A constant acceleration would make the speed grow **for ever**. A real car reaches a greatest speed, because the resistance grows with the speed.

## With vectors i and j
find: r = ut + half at squared, vector suvat, velocity vector, position vector after t seconds

Each part on its own:
**$$vec(v)=vec(u)+vec(a)*t$$**
**$$vec(r)=vec(r_0)+vec(u)*t+1/2*vec(a)*t^2$$**
There is no vector $v^2=u^2+2a*s$.
@ aqa
The booklet has the vector ones too.
@ edexcel
The booklet has the five **without** vectors only.
@ all
> $vec(u)=3vec(i)+4vec(j)$ and $vec(a)=2vec(i)-vec(j)$, t = 2
1. Velocity:
**$$vec(v)=(3+4)vec(i)+(4-2)vec(j)=7vec(i)+2vec(j)$$**
2. Speed: $sqrt(7^2+2^2)=√53=7.28$ m s⁻¹
3. Displacement:
**$$6vec(i)+8vec(j)+1/2*(2vec(i)-vec(j))×4=10vec(i)+6vec(j)$$**
"Moving parallel to i": the j part of **v** is 0.

## Derive them
find: prove the suvat equations, derive v = u + at from a graph, using integration

**From the graph:** the gradient is a:
$$a=(v-u)/t$$
so $v=u+a*t$. The area is a trapezium:
$$s=1/2*(u+v)*t$$
**Put the first into the second:**
$$s=1/2*(u+u+a*t)*t=u*t+1/2*a*t^2$$
**No t:** put $t=(v-u)/a$ into $s=1/2*(u+v)*t$:
$$2a*s=(v+u)(v-u)=v^2-u^2$$
**With calculus:** v is u at t = 0, so c = u:
$$v=∫a*dt=a*t+c=u+a*t$$
$$s=∫(u+a*t)*dt=u*t+1/2*a*t^2$$

## Go on
[Constant Acceleration](solve:Constant Acceleration)
[Motion with Vectors i, j](solve:Motion with Vectors i, j)
[Projectiles](note:Q5)
