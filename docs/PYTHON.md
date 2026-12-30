# Python in CG100+

The Python app runs MicroPython 1.29. There is nothing to switch on, and your scripts stay where they are.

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
| `json` | save lists and dictionaries as text, and read them back, as on a computer (`dumps`, `loads`, `dump`, `load`) |
| `string`, `io`, `sys`, `gc`, `errno` | as in Python on a computer |

### In the language

    x = 2/3
    print(f"x is {x:.3f}")          # x is 0.667
    if (n := len("hello")) > 3:
        print(n)                    # 5
    a, *rest = [1, 2, 3]            # rest is [2, 3]
    big = 1_000_000

## Compiled scripts (.mpy)

A script compiled on a computer with MicroPython's `mpy-cross` can be imported, or run from the file list. It does not have
to be compiled on the calculator, which helps with a long module.

    pip install mpy-cross==1.29.0.post2
    mpy-cross mine.py                     # makes mine.mpy

- Copy `mine.mpy` to the calculator, next to your scripts. `import mine` finds it. **File > Open** runs it in the Shell: there is no text to edit.
- No options are needed. Leave out `-march` and `-X emit=native` or `viper`: native code is for another processor, and the file is refused.
- Any `mpy-cross` from 1.19 on makes the same kind of file (version 6). Use 1.29 if you can: it is the version on the calculator.
- If `mine.py` is there too, it goes first, as on a computer.
- The file is checked before it runs. One that is damaged, of another version or with native code gives a `ValueError` that says so.

## Good to know

- **AC** stops any script, also in the middle of a long sort or a file. After an error, Editor opens at the line it is in.
- Your own file comes before a module of the same name: with a `statistics.py` of yours, `import statistics` takes yours.
- Whole numbers can be any length. Decimals are kept as on a computer but printed to 16 figures: `0.1 + 0.2`
  prints `0.3`, and is still not equal to `0.3` (compare with `math.isclose`).
- A script has up to 1 MB of memory. One that needs more stops with `MemoryError`; nothing else is lost.
- `pandas` and `scipy` are not there. `numpy` is, in part: below.
- `random` numbers differ from run to run. `random.seed(1)` first gives the same ones each time.

## numpy

    import numpy as np
    x = np.array([1, 2, 3, 4, 5])
    y = np.array([2.1, 3.9, 6.2, 8.1, 9.8])
    m, c = np.polyfit(x, y, 1)          # the line of best fit
    print(y.mean(), y.std())
    print(y[x > 2] * 10)                # [62. 81. 98.]

    A = np.array([[2, 1], [1, 3]])
    print(np.linalg.solve(A, [5, 10]))  # [1. 3.]
    print(A @ np.linalg.inv(A))

    import matplotlib.pyplot as plt
    t = np.linspace(0, 2 * np.pi, 100)
    plt.plot(t, np.sin(t))
    plt.show()

It is the part `CGNUMPY.CGP` (45 KB), read when a script imports it. Without that file `import numpy` is an ImportError that says so, and
everything else is as it was. CATALOG > numpy lists what is there. On a word, TOOLS shows what it does and an example, and OK types the example.

| | |
|---|---|
| make | `array` `asarray` `arange` `linspace` `logspace` `zeros` `ones` `full` `empty` `eye` `diag` `copy` |
| use | `+ - * / // % **`, comparisons, `& | ^ ~`, `@`, `a[2]` `a[1, ::2]` `a[a > 3]` `a[[0, 2]]` and the same to change them, `for`, `in`, `len` |
| shape | `.shape` `.size` `.ndim` `.dtype` `.T` `reshape` `flatten` `transpose` `concatenate` `flip` `roll` `astype` `tolist` |
| sums | `sum` `prod` `mean` `median` `var` `std` `min` `max` `argmin` `argmax` `any` `all`, of everything or along an `axis`; `diff` `sort` `argsort` |
| maths | `sin` `cos` `tan` and their inverses (`arcsin` or `asin`), `sinh` ..., `arctan2`, `exp` `expm1` `log` `log2` `log10` `sqrt` `abs` `floor` `ceil` `round` `radians` `degrees`, `pi` `e` `inf` `nan` |
| choose | `where` `nonzero` `clip` `maximum` `minimum` `equal` `not_equal` `isnan` `isinf` `isfinite` |
| matrices | `dot` `matmul` `cross` `trace`, `linalg.solve` `linalg.inv` `linalg.det` `linalg.norm` |
| curves | `polyfit` `polyval` `interp` `trapezoid` (or `trapz`) |
| chance | `random.rand` `random.randint` |

It prints as numpy on a computer does. An array has up to 4 dimensions, and as many numbers as fit: 100,000 decimals do. AC stops it too.

Not there: `eig`, `qr`, `fft`, `roots`, `cumsum`, `vstack`, `unique`, `histogram`, the other random numbers, `set_printoptions`, arrays of words.
What differs from numpy on a computer:

- One number out of an array is Python's own: `a.sum()` shows `6`, where new versions of numpy show `np.int64(6)`.
- `@` and `dot` are for one and two dimensions, and `axis` is one number or none.
- A few error messages are shorter.

## Scripts made for a NumWorks

`kandinsky` (its screen), `ion` (its keys) and `time.monotonic()` are here, so scripts published for that calculator run: copy the .py file over
and run it.

    from kandinsky import *
    from ion import *
    x = 145
    while not keydown(KEY_BACK):
        fill_rect(x, 100, 30, 30, "red")
        if keydown(KEY_RIGHT): x += 1
        if keydown(KEY_LEFT): x -= 1

- The screen is NumWorks' 320 by 222, in the middle and black round it. `color` `fill_rect` `draw_string` `set_pixel` `get_pixel` do what they do there,
  with the same shades for the names. A theme leaves its colours alone.
- When the script ends its picture stays until BACK. **AC** stops it.
- A key of NumWorks' that has no key of that name here is one near it: the toolbox is CATALOG, var VARIABLE, backspace DEL, ln the fraction key, log
  TOOLS, i SETTINGS, pi PAGE UP, ans FORMAT. On/off is the calculator's own.
- Its `turtle` and `matplotlib` are Casio's here, on Casio's screen: a script that uses one of those together with `kandinsky` shows only
  `kandinsky`'s picture.

## Differences from Casio's Python

- `sort()` and `sorted()` keep the order of what is equal, as Python does. Casio's may swap them.
- An error for a missing colon or a wrong indent names the line it is on. Casio's names the one after it.
- A script can call itself deeper before it stops with a `RuntimeError`.
- `open()` opens a file. In Casio's Python it can't.
