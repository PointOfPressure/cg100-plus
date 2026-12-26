# fx-CG50 add-ins on the fx-CG100

Add-ins made for the fx-CG10, fx-CG20, fx-CG50 and Graph 90+E run on the fx-CG100 with one more file in the storage, `CG50.g3a`. It is separate from CG100+: without it nothing changes, with
it nothing else does.

## Using it

1. Copy `CG50.g3a` and the add-in's `.g3a` to the calculator, and the files that belong to it (a game's levels, a `.wad`, a `.gb`).
2. Open the add-in from the list of add-ins, as any other. The loader sees that it is an fx-CG50 add-in; its details (VARIABLE) say *Made for fx-CG50*.
   With a loader from before 2.1, open *CG50 add-ins* instead: it has a list of its own.

**HOME** always opens a menu: *Go on*, *Keys*, *Exit the add-in*. SHIFT AC switches off.

### Keys

The fx-CG100 has no F1 to F6. The top row of the keypad stands in for them; the key sheet comes up the first time and is under HOME > Keys:

| here | there | | here | there |
|---|---|---|---|---|
| x, a/b, √, ^, x², e^ | F1 to F6 | | BACK | EXIT |
| TOOLS | OPTN | | OK | EXE |
| VARIABLE | VARS | | Page up | → (store) |
| FORMAT | F↔D | | Page down | (−) |
| \|< and >\| | log, ln | | SETTINGS | SET UP |

With CATALOG held down the top row is what is printed on it. For an add-in that needs those keys more than F1 to F6 (a calculator, an editor), 2 on the key sheet swaps the two. That is
remembered for each add-in.

### Files

An add-in may read files, make new ones, and change those it made. Before it changes or deletes any other file you are asked. Add-ins, CG100+'s files and the loader's
can't be changed by it. What it keeps in the fx-CG50's main memory is in `CG50MCS.BIN`; which files are whose and the key choices are in `CG50.CFG`.

### When something is missing

*needs something that this calculator hasn't got (call 1A2C)*: the add-in asked for a function of the fx-CG50's OS that isn't there. *Go on without* often does.
*has stopped*: it did something impossible. The calculator goes on; the numbers are for a bug report.

What doesn't run: Casio's own add-ins (Geometry, Physium, Probability Simulation, Picture Plot: the fx-CG100 has most of them built in), what needs the 3-pin cable, and overclocking (Ptune starts, but
its settings do nothing here).

## How it works

The processor is the same one, so the add-in's code runs as it is, at full speed. `cg50/` in this repository:

| file | |
|---|---|
| start.S, main.c | the entry, the way in and out, the call gate, the exception table |
| addin.c | is it an fx-CG50 add-in; reading it in; the addresses in it that are changed |
| trap.c | the display chip, keyboard, DMA and other hardware: addresses without a page, so each access comes here and is done as this calculator needs it. Pixels go at full speed |
| calls.c | the fx-CG50 OS's functions, by number |
| keys.c | the keyboard as an fx-CG50's; GetKey |
| files.c, heap.c, store.c | files and who may change them, malloc, what is remembered |
| ui.c | the key sheet, the menu, messages |

- **Is it one?** Every fx-CG50 add-in calls that OS through the address 0x80020070. One that also has the fx-CG100 loader's signature ('MPM0') or an address of this OS is
  for this calculator. The loader (cu-loader, `cg50_code()`) and addin.c ask the same.
- **The hand-over:** the loader runs CG50.g3a with tag 0x30 in the info list: the address of the add-in's path (UTF-16). CG50.g3a has to be 64 KiB or less: it is linked for the
  last 64 KiB under the loader.
- **A new call:** its number and function in calls.c's list, in the order of the arguments libfxcg gives. If a real add-in used it, name it in the commit.
- **Build:** `./build.sh cg50`. **Test:** `cgos/tests/v210cg50test.py` with `cg50/test/t50.c`, an add-in of our own that does what real ones do, one thing for each key. Other people's
  add-ins never go into this repository.
