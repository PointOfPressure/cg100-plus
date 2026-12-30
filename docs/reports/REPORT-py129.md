# REPORT-py129: MicroPython 1.29, files and time in the Python app (23 Dec 2026)

Asked for: the Python app on MicroPython 1.29, with file and time libraries.

## What it is

- **+ off:** nothing changes. The app runs Casio's own MicroPython 1.9.4 (`cgos/mpy`), as OS 02.20 does.
- **+ on:** the app runs MicroPython 1.29.0 (`cgos/mpy129`): f-strings, `:=`, `with`, `json`, `re`, `struct`, `sys`,
  `heapq`, `binascii`, `io`, `errno` and so on, and two new libraries:
  - **files**: `open()` (r, w, a, x, with b and +), `os` (`listdir mkdir rmdir remove rename stat getcwd`) and `os.path`
    (`exists isfile isdir getsize join basename dirname splitext`).
  - **time**: `time localtime gmtime mktime sleep sleep_ms ticks_ms ticks_diff` and the rest of MicroPython's `time`.
- Catalog has two more groups after Casio's eight, "os" (with `open()` and what an open file does) and "time". Casio's seven
  lists stay as they are; "All" and the Editor's suggestions have the new words too. Only with the + on.
- turtle, matplotlib.pyplot and casioplot are Casio's as before, now also under 1.29.

## Keeping files safe

- What Memory protects (`fx_protected`: CG100+'s settings, variables, password files, start files, CGOS.g3a, EACT.g3a)
  and the OS's own (`@MainMem`) cannot be opened, renamed, replaced or deleted. The script gets
  `OSError: CGOS.g3a is protected`.
- `rename` never replaces a file. `rmdir` only takes an empty folder.
- A file is kept in memory and written once, when it is closed, flushed, looked at by something else, or the script
  ends (also after an error or AC). The new one is written beside the old one, read back, and then takes its place.
- A script that changes the file open in the Editor: the Editor shows the new text, unless it has changes not saved.

![The Python app with the + on](../shots/py129/python-129.png)

## Checked (Mac and simulator only: not run on a calculator)

- `py129test.py`: 111 of 111. The language against the PC's Python; files; every protected name in 8 spellings with
  every call; the power cut at each step of a write (old file or new one, whole); a full storage; AC; time; turtle,
  pyplot and casioplot pixel for pixel the same as with 1.9.4.
- MicroPython 1.29's own tests (basics, float, extmod, io, misc, as far as the app has the modules): 648 of 668. The
  other 20: t-strings (not in this build), `unittest`, `string`, `sys.stdin.fileno`, wording of errors and other details.
- `v101pythontest.py`: 1687 of 1695 here, without the scrape's frames (`tests/ref` is not on this Mac). The 8 are the
  same with the simulator from before this change (the first letter typed with the + off).
- The neighbours: memfilestest 258 of 258, locktest 154 of 154, v110filestest 39 of 39, v200langtest 27 of 27,
  v200countrytest 53 of 53; v110searchtest 366 of 368 and v1hookstest 35 of 47, both as before this change.
- CGOS.g3a: 2,634,164 bytes (limit 3 MiB = 3,145,728); EACT.g3a builds too, 1,898,400 bytes.

## Known

- MicroPython is not the PC's Python: no steps in a string's slice (`s[::-1]`), no `[*a, 9]`, no `1,000` in formats, a
  float's last digit can differ, a set or dict keeps no order.
- Strings are one byte a letter (Latin-1), as in Casio's. Folders go three deep, as the storage's do.
- Not measured on a calculator: speed, how long a write takes, the memory a script gets.
