# Python in CG100+

With the + on, the Python app runs MicroPython 1.29. Casio's own Python (MicroPython 1.9.4) runs when the + is off. There
is nothing to install or switch on, and your scripts stay where they are.

Scripts written for Casio's Python run as they did: `math`, `random`, `turtle`, `matplotlib.pyplot` and `casioplot` are
all there, with the same pictures, the same decimals and the same error messages.

## What is new

The modules and their words are also in CATALOG inside the Python app.

### Files

A script can read and write files. They are kept beside your scripts and show in the Memory app.

    with open("marks.csv", "w") as f:
        f.write("Ann,71\n")
        f.write("Bo,64\n")

    for line in open("marks.csv"):
        name, mark = line.strip().split(",")
        print(name, int(mark))

`import os` for `os.listdir()`, `os.remove("a.txt")`, `os.rename("a.txt", "b.txt")`, `os.mkdir("Data")` and
`os.path.exists("a.txt")`.

- What a script writes goes to the storage when the file is closed, or when the script ends. If the storage is full the
  script stops with `OSError: [Errno 28] No space left on device` and the old file stays as it was.
- CG100+'s own files, add-ins and Casio's system files are protected: a script can't open, change or delete them.

### Statistics and data

    from statistics import *
    data = [2, 4, 4, 5, 7, 9]
    print(mean(data), median(data), stdev(data))
    print(NormalDist(100, 15).cdf(120))

| Import | For |
|---|---|
| `statistics` | mean, median, mode, standard deviation, quartiles, correlation, the Normal distribution |
| `fractions` | exact fractions: `Fraction(1, 3) + Fraction(1, 6)` is `Fraction(1, 2)` |
| `itertools` | permutations, combinations, running totals |
| `functools` | `reduce`, `partial`, `lru_cache` |
| `collections` | `deque`, `namedtuple`, `OrderedDict` |
| `heapq`, `array`, `struct`, `binascii` | priority queues, compact lists, bytes and bits |

`math` also has `gcd`, `lcm`, `comb`, `perm`, `factorial`, `prod`, `hypot`, `dist` and `cbrt`. `random` also has `shuffle`,
`sample`, `choices` and `gauss`. `cmath` does complex numbers.

### Time, text and the rest

| Import | For |
|---|---|
| `time` | `time.sleep(0.5)`, `time.ticks_ms()` to time something, `time.localtime()` |
| `datetime` | dates and the days between them |
| `re` | search text with a pattern |
| `json` | save lists and dictionaries as text, and read them back |
| `string`, `io`, `sys`, `gc`, `errno` | as in Python on a computer |

### In the language

    x = 2/3
    print(f"x is {x:.3f}")          # x is 0.667
    if (n := len("hello")) > 3:
        print(n)                    # 5
    a, *rest = [1, 2, 3]            # rest is [2, 3]
    big = 1_000_000

## Good to know

- **AC** stops any script, also in the middle of a long sort or a file. After an error, Editor opens at the line it is in.
- Your own file comes before a module of the same name: with a `statistics.py` of yours, `import statistics` takes yours.
- Whole numbers can be any length. Decimals are kept as on a computer but printed to 16 figures: `0.1 + 0.2`
  prints `0.3`, and is still not equal to `0.3` (compare with `math.isclose`).
- A script has up to 1 MB of memory. One that needs more stops with `MemoryError`; nothing else is lost.
- `numpy` and `pandas` are not there: they are far bigger than the calculator's memory.
- `random` numbers differ from run to run. `random.seed(1)` first gives the same ones each time.

## Differences from Casio's Python

- `sort()` and `sorted()` keep the order of what is equal, as Python does. Casio's may swap them.
- An error for a missing colon or a wrong indent names the line it is on. Casio's names the one after it.
- A script can call itself deeper before it stops with a `RuntimeError`.
- `open()` opens a file. In Casio's Python it can't.
