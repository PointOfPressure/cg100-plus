ref: aqa DE5, edexcel D1 4.4, ocr 7.05e, mei AN9b
group: Discrete: Critical Path Analysis, edexcel D1: Critical Path Analysis
option: Discrete, edexcel D1, mei Modelling
find: Gantt chart cascade diagram resource histogram resource levelling workers scheduling delay lower bound for number of workers aqa DE6 DE4 edexcel D1 4.5
find: draw a cascade diagram for the project, draw a resource histogram, find the minimum number of workers, effect of a delay on the completion time

# Gantt Charts, Workers

**Cascade diagram (Gantt chart):** a bar for each activity from its earliest start; float dotted after it.
**Resource histogram:** the workers needed in each week.

## The example
find: resource levelling

| | Weeks | Start | Float | Workers |
|---|---|---|---|---|
| A | 2 | 0 | 4 | 1 |
| B | 6 | 0 | 0 | 2 |
| C | 3 | 2 | 5 | 3 |
| D | 3 | 6 | 0 | 1 |
| E | 4 | 9 | 1 | 1 |
| F | 5 | 9 | 0 | 2 |

```fig 156
let W=22
text 14 10 "A"
box 50 2 2*W 16 "A" fill:blue
line 50+2*W 10 50+6*W 10 dot
text 14 30 "B D F"
box 50 22 6*W 16 "B" fill:red
box 50+6*W 22 3*W 16 "D" fill:red
box 50+9*W 22 5*W 16 "F" fill:red
text 14 50 "C"
step 1
box 50+2*W 42 3*W 16 "C" fill:blue
line 50+5*W 50 50+10*W 50 dot
step 2
box 50+6*W 42 3*W 16 "C" fill:blue
line 50+9*W 50 50+10*W 50 dot
step
text 14 70 "E"
box 50+9*W 62 4*W 16 "E" fill:blue
line 50+13*W 70 50+14*W 70 dot
line 50 150 50+14*W 150
line 50 90 50 150
text 40 141 "1" c
text 40 117 "3" c
text 40 93 "5" c
step 1
poly 50 150 50 114 50+2*W 114 50+2*W 90 50+5*W 90 50+5*W 126 50+6*W 126 50+6*W 138 50+9*W 138 50+9*W 114 50+13*W 114 50+13*W 126 50+14*W 126 50+14*W 150 fill:green
cap Earliest starts: up to **5** workers in weeks 3 to 5
step 2
poly 50 150 50 114 50+2*W 114 50+2*W 126 50+6*W 126 50+6*W 102 50+9*W 102 50+9*W 114 50+13*W 114 50+13*W 126 50+14*W 126 50+14*W 150 fill:green
cap **Levelled:** C moved to its float, weeks 7 to 9. Now **4** at most
```

## Level the workers
find: resource levelling heuristic

1. Critical activities stay where they are.
2. Move others **inside their float**, away from the peak, the ones with most float first.
3. Check what comes after each: C must end before E starts.

@ edexcel mei
## Fewest workers
find: edexcel D1 4.6, schedule the activities, minimum number of workers to complete the project in the shortest time

Now one worker for each activity, and the project in its shortest time.
1. **At least:** (sum of the durations) ÷ (shortest time), rounded up. Here $23/14=1.6$: **2**.
2. A free worker takes an activity that **can start**. If there are several: the one with the smallest **latest finish**.
3. Who begins an activity finishes it, without a break.
| Worker | Activities |
|---|---|
| 1 | B 0–6, D 6–9, F 9–14 |
| 2 | A 0–2, C 2–5, E 9–13 |

Two workers do it in 14 weeks, and one can't: **2** is the least.
- The chart shows a bound too: activities that **must** all run at one moment need a worker each.
@ all

## Too few workers
find: restricted resources, minimum number of workers

- **At least:** (sum of duration × workers) ÷ time, rounded **up**. Here $2+12+9+3+4+10=40$, and $40/14=2.9$: **3 or more**.
- That is only a lower bound: it may not be enough.
- With **3** workers the example takes **17** weeks: C needs all three, so C 9–12, then E and F from 12, F ends at 17.
+ Give each activity its new start and end, and say what they wait for.

## A delay
find: activity is delayed, new minimum completion time

Delay ≤ float: the project isn't late. Delay > float: late by **delay − float**.
E takes 3 weeks more: 3 − 1 = 2 weeks late, so 16 weeks.
A shorter **critical** activity helps only until another path is the longest: work the times out again.

## Limits of the model
Durations are only estimates. Workers may not be able to do each other's jobs. Bad weather or missing material isn't in it.

## Go on
[Workers and histogram](form:Workers, Histogram)
[Critical path](note:DE1)
