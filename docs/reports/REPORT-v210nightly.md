# v210nightly: GitHub's free machines look for wrong answers every night

Every night at 02:40 UTC 16 of GitHub's free machines ask the simulator questions made from the date, and SymPy and mpmath say what is right. Trying it here,
about 20 minutes and 39,800 questions, found four mistakes; all four are mended. The last 9,240 questions, asked with all four mended, gave nothing new.
It starts by itself once this is on `main`. It has not run on GitHub yet: each step was run here instead, in a fresh clone.

## Found and mended

| Typed | It said | Now | Why it was wrong |
|---|---|---|---|
| `dsolve(sqrt(Y),0,1)` | y = x²/4 − x + 1 | y = x²/4 + x + 1 | A wrong answer. The constant was taken after squaring, so it could belong to the other root. It is now taken from the line before (2√y = x + C). `cas_ode.c` |
| `integrate((x+5)e^(~3x),1,4)` after another integral by parts | "F(x)=−5(x+5)+1/3" in the Working | the same lines as by itself | The parts of the integral before were still there. The answer was right. `cas_int.c` |
| Discrete X, values −4 and −2 | "E(X²) = −4²×1/2+..." in the Working | "(−4)²×1/2+..." | No brackets round a negative that a small ² follows. `cas_cmd.c`: for every line made that way (√3² stays without) |
| Mean value of sin x, 1 to 4 | "Mean = cos(1)−cos(4)÷3" in the Working | "(cos(1)−cos(4))÷3" | No brackets round a sum that is divided. The same place |

Each has its checks in `nightlytest.py`, part 5.

## What there is now

- **`cgos/tests/nightly.py`**: `run`, `again SEED KIND`, `show`, `merge`, `kinds`. A finding has the seed, what is typed, what CG100+ says, what is right, how that was
  checked, and a command to see it. It is made smaller until nothing can be left out, and the same cause is listed once.
- **`cgos/tests/nightly_kinds.py`**: 52 kinds of question. Commands of Calculate: calculus, equations, trig in a range, series, differential equations, complex numbers,
  matrices, vectors. Forms of Solve a Question: distributions, tests, mechanics, triangles, circles, polar areas, numerical methods. And GCSE fractions and surds, the values graphs are
  drawn from, and every line of the Working that is a plain equality.
- **`.github/workflows/nightly.yml`**: one build, 16 machines of 18 minutes (stopped at 25 whatever happens), one page. Red only for something new.
- **`cgos/tests/nightly-known.txt`**: empty; nothing had to be put there.
- **`cgos/tests/nightlytest.py`**: 206 checks, about 40 CPU seconds.

How the brief's "skipped when main hasn't changed and the seeds of the week are done" is done: a week has three nights for one state of `main`. After three
good ones it waits for a change or for Monday. A run may only read, so a good night is remembered by an empty cache with its name. Started by hand it always runs.

## How it was checked

- **The checker's own mistakes.** The first runs named about 35 causes; all but the real ones above were the checker's fault, and each was looked at by hand and mended there.
  Where it can't tell it says "not sure" (about 1 in 200 answers), and that is never a finding.
- **It does catch things.** In 51 of the 52 kinds a right answer with a number changed is called wrong; the last, lines of Working, has false lines of its own. This test found that forms' answers with a unit
  ("103.24 m") were only checked by the value inside, not by what is shown; now both are.
- **Crash, hang, lie.** A simulator made to do each on some questions: every one found, no other, and made smaller.
- **The workflow.** Build, pack and unpack, two of the 16 parts for 1.5 minutes each, merge and page, in a fresh clone with an empty HOME and 4 processes. Two parts of 16 are there, so the page
  says 14 gave no answer and is red, as it should be. SymPy 1.12 with mpmath 1.2.1 gives the same as 1.14 here.
- **Not checked:** GitHub itself: the caches, the start by the clock, how many questions a night gets. actionlint isn't on this PC; the file loads as YAML, and `nightlytest` checks its rules (pinned
  actions, read only, standard machines, an end to every job).

## For a later job: what it can't do, or not well

None of these is a wrong answer. All but the last two say an error or nothing.

| Typed | Now | Could be |
|---|---|---|
| `sumseries(1/(R(R+1)),R,1,N)`, also R+2, R+3, from 4 or 5, to 2N | Math ERROR | The method of differences: an A-level Further question |
| `inverse((5x-9)^(3))` | Math ERROR | (∛x+9)/5 |
| `integrate(tan(x)sec(x)^(4))`, `integrate(tan(2x)^(3),...)` | Math ERROR | u = tan x or sec x |
| `dsolve(~3(1+Y^(2)),0,3)` | Math ERROR | y = tan(arctan 3 − 3x) |
| `dsolve2(1,6,25,x^(2)+1,~2,~2)` | Math ERROR | Polynomial on the right with complex roots and conditions |
| `solve(sqrt(3x+1)-sqrt(x-2)=2)` | Math ERROR | "No Real Roots": it has none |
| Eigenvalues of a matrix whose eigenvalues are complex | No eigenvalue shown | Say that they are not real |
| A binomial tail near 10⁻²⁹ | 1.585×10⁻²⁹ for 1.578×10⁻²⁹ | Nobody is asked for it; taken as right |
| cos x/cos 5x at 270° in a graph | −0.214 | No value there: 0/0 |

## For Criftal

Nothing wrong was found in GCSE's fractions and surds. A new GCSE or science form is not looked at until it has a kind in `nightly_kinds.py` (cgos/tests/README.md, "Every night").

## Other

- No screen changed but those lines of Working, so there are no pictures. Nothing here needs the real calculator.
- No other repository was touched. The inbox had no notes.
