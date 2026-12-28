# mendlatepub: latetest on GitHub

**In short:** the add-in was right, the test was not. `latetest` said that Python 1.29's part (`pyplus`) never makes room for the Solve forms (`solve`). It does. Not seen on GitHub yet: the next run on `main` shows it.

**What was wrong.** It is not the missing OS image: on this PC `run.sh --public latetest` was green before the change too, and 76 of the test's trips with Python in them gave the same turns with the image and with the stand-in.
The difference is the processor.

- The test closes a part only when nothing on the stack points into it.
- When a function of the C library is called for the first time, its lazy binder saves all registers on the stack. Where, and how much of it stays, depends on the processor.
- One of them held the start of `pyplus`, which the test itself had just given to `mprotect()`. The test took it for code still running and left the part open.
- Only 3 of those 76 trips close Python for Solve, so nothing else covered for it.

Seen here by telling the C library that the processor has no XSAVE (`GLIBC_TUNABLES=glibc.cpu.hwcaps=-XSAVEC,-XSAVE`): the turn was missing in 12 runs of 12, and came back when everything was bound at the start.
Which processor GitHub's machines have, and that it is this same address there, was not looked at.

**What changed** (`cgos/tests/latetest.py` only, nothing in the add-in):

- The test's simulator is linked with `-z now`: nothing is bound at a first call, so those registers are not saved.
- The start of a part's memory is no call in progress: its first page has no code.
- One new check: Python is closed for a form with XSAVE masked as well. No case was taken out.

**How it was checked.** Each of the two alone gives the turn in all 168 runs (seven kinds of processor, bound at the start or not).

| suite | before | now |
|---|---|---|
| latetest, `baseline.txt` and `public.txt` | 3773 | 3774 |
| groupstest, `public.txt` | 104 | 105 |

`run.sh --public latetest groupstest` is green, with none skipped. `--update` also took out lines of `public.txt` that merges had left there twice; the higher number was kept, as the file is read.

Nothing here needs a real calculator. No other repository was touched.
