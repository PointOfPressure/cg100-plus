# REPORT mend7: the larger search panel meets the typeset Working

**v210bigsearch (with v210findit in it) is merged with `main`, which has v210working and TeX Typing since. Both features are whole. Two faults of the Working came to light and are mended.**
Checked in the simulator and the emulator; nothing here has run on a real calculator.

## A better path

Every page has 64 KB less memory than before, and no feature took it. The add-in's image is mapped in pages of 64 KB. `main` ended 5.6 KB before the end of one; with this branch the image is 1.7 KB into
the next, and the rest of that page is lost. Proof: `main` alone with 7 KB of padding has the same 64 KB less (Units: 3,369.9 KB, padded 3,305.9, this branch 3,321.9).

The next job that adds a few KB to the core would have met it. Saving 1.7 KB here would only have passed it on. Right would be to give the unused end of the last page to the heap, about 62 KB
on every page. That is a change in `lib/` (codemap, the heap's areas), shared with cg100-sdk, and wants a job of its own with a trial on a real calculator.

No request for memory was refused, also with every part installed. The least there is: Slope Field in OLED, 338 KB (401 on `main`). 39 lines of `v210perftest.txt` are recorded lower for this.

## The faults

**1. The heading.** TOOLS > Show Working after `FMin(` or `FMax(` could say "Work out FMin(...)" where "Minimum, y = ..., 0 ≤ t ≤ 350" belongs. The command's name was compared without the 0 at its end, so
what lay behind it in memory decided. It is in `main` too, where it happened to go well. One line in `workview.c`; `opt1test` holds it (it failed before, passes now).

**2. Old letters when memory is short.** A form's result keeps Casio's letters when too little can be freed. In a dark theme with Menu Animations, with a Computer Science and a Discrete tool opened before,
de Moivre's result fell to that: the answer was right, the letters were the old ones. Before a form opens, CG100+ closes parts of other subjects until there is room; that sum (`trim()` in `parts.c`) didn't
know about the letters and left 228 KB in the worst case. It keeps 48 KB more now, and that case has 441 KB instead of 279. TeX Typing met the same fault on `main` and lets the letters ask for 240 KB instead of 256;
both changes are in.

Adding 256 KB was tried first and refused: Casio's apps were closed too, and opening one again cost 50 ms. They have 107 KB in hand, so with 48 none is closed (`v103perftest` 93 of 93).
`partstest` and `partsgiactest` found it and hold it.

## How the conflicts were settled

- **Languages** (es, fr, it, nl, pt): every row of both sides, one row a key. "Differentiate from first principles" was on both; `main`'s translation is kept (Dutch differed by its verb's form).
- **`x_eqx.c`**: the result's Tools list is one of ours (`popup_list_own`) and keeps the result behind it, as the Working needs.
- **`settings.h`**: TeX Typing's setting first, as on `main`, then the search counter of v210findit.
- **Suites**: both sides' changes. Counts: none lower; `latetest` 3,827 and `v200onbtest` 409 are both sides' new checks together.
- **Recorded screens** (`opt1_screens.txt`, `pfix1test_frames.txt`): screen by screen, the side that changed it; the merged build then had to draw exactly that. What it drew otherwise was looked at:
  one was the first fault above; two are the same keys choosing another row of the new search, so another form is open, as v210bigsearch had recorded; ten are the search for "EX", the same rows with
  a scroll bar a few pixels shorter, because TeX Typing is one entry more.

One time, the Working in Practise in OLED (94 ms, 84 before), depends on what the keys before it left in memory: with them pressed at another pace `main` without this branch took 94.2 ms and with it 93.8.

Not from this job: `v1apps2test` fails now and then on a busy PC (one run in six when tried), a Memory screen 42 to 48 pixels apart. It is the last figure of the free space, 13752 or 13756 KBytes: the simulator
counts it from the disk blocks of the test's files, which the PC may not have written yet. `main` does the same (7 of 900 screens, 12 of 900 here). It wants the files' sizes instead.

The last step is `run.sh --touched` on the final commit; its result is in the job's closing message, as nothing is committed after it. Inbox: no notes. For Criftal: nothing found.
