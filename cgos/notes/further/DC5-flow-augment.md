ref: aqa DC5, edexcel D2 3.2, mei AN12b
boards: aqa edexcel mei
group: Discrete: Network Flows, edexcel D2: Flows, mei Modelling with Algorithms: Networks
option: Discrete, edexcel D2, mei Modelling
find: flow augmentation labelling procedure potential increase decrease backflow excess capacity initial feasible flow augmenting path aqa DC4 supersource supersink multiple sources sinks edexcel D2 3.4
find: use flow augmentation to find the maximum flow, indicate potential increases and decreases of the flow, add a supersource and a supersink

# Flow Augmentation

Start with any flow. While there is a path from S to T with room on every arc, send more along it. When there is none, the flow is the largest.

## Two labels on each arc
find: potential increases and decreases, labelling procedure

> Potential **increase** = capacity − flow (forwards)
> Potential **decrease** = flow (backwards)
Capacity 10, flow 7: 3 forwards, 7 backwards.

## Method
1. Write both labels on each arc.
2. Find a path S to T: forwards use the increase, backwards the decrease. None may be 0.
3. Extra flow = the **smallest** label on the path.
4. Take it off the labels you used, add it to the opposite ones.
5. Write path and flow in the table. Again from 2.

## Worked example
```fig 122
size 10
step 1
mark SA green thick
mark AB green thick
mark BT green thick
step 2
mark AT red thick
mark BT red thick
step
node S 36 60
node A 170 18
node B 170 102
node T 320 60
step 1
to S A "7/10"
to S B "8/8"
to A B "0/3"
to A T "7/7"
to B T "8/9"
nodes
cap Flow/capacity. Flow 15. S A B T has room 3, 3, 1: send **1**
step 2
to S A "8/10"
to S B "8/8"
to A B "1/3"
to A T "7/7"
to B T "9/9"
nodes
cap Flow **16**. AT and BT are full: no way to T. The largest
```
| Path | Extra flow |
|---|---|
| start | 15 |
| S A B T | 1 |
| **Largest flow** | **16** |

+ Then prove it with a cut of the same value.
! Using an arc backwards that has no flow.

## Several sources or sinks
find: supersource supersink, add a supersource and supersink to the network

- **Supersource S:** arcs from S to every source.
- **Supersink T:** arcs from every sink to T.
- Capacity of a new arc: at least all that can **leave** that source (or **reach** that sink).
They change the network to one source, one sink. They do **not** make the largest flow larger.
+ A source has only arcs going **out**, a sink only arcs coming **in**.

## Go on
[Largest flow](form:Maximum Flow)
[Cuts](note:DC1)
@ aqa edexcel
[Lower limits](note:DC6)
@ all
