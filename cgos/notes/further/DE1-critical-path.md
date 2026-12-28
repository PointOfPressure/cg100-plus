ref: aqa DE1, edexcel D1 4.1, ocr 7.05a, mei AN8
group: Discrete: Critical Path Analysis, edexcel D1: Critical Path Analysis
option: Discrete, edexcel D1, mei Modelling
find: edexcel D1 4.2 4.3, ocr 7.05c
find: critical path analysis activity network precedence earliest start time latest finish time float critical activity minimum completion time duration activity on node aqa DE2 DE3 ocr 7.05b mei AN9
find: find the earliest start time and the latest finish time for each activity, write down the critical path, determine the float of activity

# Critical Path Analysis

**Forward** for the earliest start (take the **largest**), **backward** for the latest finish (take the **smallest**).
> Float = latest finish − earliest start − duration
**Critical:** float 0. The critical path is the **longest** path: its length is the shortest time for the project.
@ aqa

## Worked example
find: activity-on-node network

| Activity | Weeks | After |
|---|---|---|
| A | 2 | – |
| B | 6 | – |
| C | 3 | A |
| D | 3 | A, B |
| E | 4 | C, D |
| F | 5 | D |

```fig 136
let U=1
step 1
box 4 22 78 22 "A"
box 4 44 26 20 "0"
box 30 44 26 20 "2"
box 56 44 26 20
box 4 84 78 22 "B"
box 4 106 26 20 "0"
box 30 106 26 20 "6"
box 56 106 26 20
box 142 22 78 22 "C"
box 142 44 26 20 "2"
box 168 44 26 20 "3"
box 194 44 26 20
box 142 84 78 22 "D"
box 142 106 26 20 "6"
box 168 106 26 20 "3"
box 194 106 26 20
box 280 22 78 22 "E"
box 280 44 26 20 "9"
box 306 44 26 20 "4"
box 332 44 26 20
box 280 84 78 22 "F"
box 280 106 26 20 "9"
box 306 106 26 20 "5"
box 332 106 26 20
cap Forward. D waits for A (2) **and** B (6): starts at 6. E waits for C (5) and D (9): 9
step 2
box 4 22 78 22 "A"
box 4 44 26 20 "0"
box 30 44 26 20 "2"
box 56 44 26 20 "6"
box 4 84 78 22 "B" fill:red
box 4 106 26 20 "0"
box 30 106 26 20 "6"
box 56 106 26 20 "6"
box 142 22 78 22 "C"
box 142 44 26 20 "2"
box 168 44 26 20 "3"
box 194 44 26 20 "10"
box 142 84 78 22 "D" fill:red
box 142 106 26 20 "6"
box 168 106 26 20 "3"
box 194 106 26 20 "9"
box 280 22 78 22 "E"
box 280 44 26 20 "9"
box 306 44 26 20 "4"
box 332 44 26 20 "14"
box 280 84 78 22 "F" fill:red
box 280 106 26 20 "9"
box 306 106 26 20 "5"
box 332 106 26 20 "14"
cap Backward from 14. D must end before E's latest start 10 **and** F's 9: 9. Critical: **B D F**
step
arrow 82 44 140 44
arrow 82 54 140 96
arrow 82 106 140 106
arrow 220 44 278 44
arrow 220 96 278 56
arrow 220 106 278 106
```
Each box: earliest start, duration, latest finish.
Shortest time: 6 + 3 + 5 = **14 weeks**
Floats:
- A: $6-0-2=4$
- C: $10-2-3=5$
- E: $14-9-4=1$
@ edexcel ocr mei

## Worked example
find: activity-on-arc network event early time late time dummy

| Activity | Weeks | After |
|---|---|---|
| A | 2 | – |
| B | 6 | – |
| C | 3 | A |
| D | 3 | A, B |
| E | 4 | C, D |
| F | 5 | D |

```fig 124
size 9
mark BB red
node 1 20 60
node 2 110 24
node 3 110 100
node 4 240 24
node 5 240 100
node 6 344 60
mark 13 red thick
mark 35 red thick
mark 56 red thick
to 1 2 "A 2"
to 1 3 "B 6"
line 110 33 110 82 dash
arrow 110 82 110 91
to 2 4 "C 3"
to 3 5 "D 3"
line 240 91 240 42 dash
arrow 240 42 240 33
to 4 6 "E 4"
to 5 6 "F 5"
nodes
text 20 82 "0 | 0" c
text 110 7 "2 | 6" c
text 110 118 "6 | 6" c
text 240 7 "9 | 10" c
text 240 118 "9 | 9" c
text 344 82 "14 | 14" c
cap Early | late time at each event. Broken: **dummies**, 0 weeks. Red: critical
```
Shortest time: 6 + 3 + 5 = **14 weeks**, critical **B D F**
Float = late time at its end − early time at its start − duration:
- A: $6-0-2=4$
- C: $10-2-3=5$
- E: $14-9-4=1$

## Why dummies?
find: explain the purpose of the dummy activity

1. **Precedence:** D needs A and B, C needs only A: a dummy from A's end to B's end.
2. **Uniqueness:** two activities between the same two events would have the same name (i, j).
@ ocr mei

## Independent and interfering float
find: independent float interfering float ocr 7.05d

Independent :: early time at its end − late time at its start − duration (0 if negative): it can't be taken by others
Interfering :: total float − independent float
C: 9 − 6 − 3 = 0 independent, 5 interfering.
@ all

## Say it for the mark
find: explain what float means, critical activity

Float :: how long an activity can be late **without delaying the project**
Critical :: any delay to it delays the whole project
- Critical path = longest path. It must go from start to end, and there can be several.
- Two activities on one path share their float: use it once.

## Go on
[Do it](form:Critical Path)
[Gantt chart, workers](note:DE5)
