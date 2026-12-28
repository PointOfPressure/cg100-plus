# v210ghfast: what GitHub says about a change, fast and right

**It has not run on GitHub yet.** Its steps were rehearsed in clean Ubuntu 24.04 containers with four processors each, with an empty home folder, on a PC that was very busy (load 80 to 290 on 24 threads).
The first runs after the merge show whether the times below hold. What to look at then is at the end.

## In short

| | before | now, expected on GitHub |
|---|---|---|
| packages, compiler | installed anew in all 8 jobs | from the cache, 2 s |
| build | 3 min | 1 to 1.5 min; 3 when a header that everything uses changed |
| suites | 5 min, 6 parts | 2 to 2.5 min, 14 parts |
| result, green | 0.5 min | 0.5 min |
| result, red | 7 min: the commit before is built and run | 0.5 min: what it said is kept |
| push to result | 8 to 15 min | about 5 min, 7 when everything has to be compiled |

The very first run has empty caches and nothing kept, so it takes longer than that.

## 1. The workflow

**Where the time went.** Two suites, v1smalltest and v200crashtest, took 1,400 of all 8,700 processor seconds, nearly all of it for compiling the simulator with memory checks, once each. v103themetest
did minutes of arithmetic on one processor while three stood still. And a red run did everything twice.

- **The checking simulator is made once** (`crashhunt.py --build`), for both suites, and not again while its sources are the same. They took 708 and 698 processor seconds, now 3 and 11. Building it takes about as long as all the rest, so on
  GitHub a job of its own, `checking`, builds it and runs the two; nothing waits for it. On a PC `run.sh` gains the same.
- **v103themetest: from 630 processor seconds to 190**, a minute in a container. It runs each screen once instead of twice (`SIM_THEMECHECK=2`: the frame as it is seen, and checked), and its arithmetic is NumPy's, in
  several processes. Checked: 504 frames and their logs are the same in one run as in two; its findings on a sample of four themes are the same file, byte for byte, as the old code's; so are its counts for 156 of the Database's frames,
  with the stand-in (all differ) and with the OS image (none does).
- **14 parts.** Each costs about 25 s to set up. With 14, a part has about 500 processor seconds, a little over two minutes. 18 would save about 25 s, and with 21 jobs a run two pushes at once would go over the 40 jobs the account may have.
- **Equal parts.** `public.py plan` shares the suites out by the seconds they took in the last run kept from `main`, on GitHub's own machines; without one by `public.txt`. In the rehearsal 11 of the 14 parts were between 475 and 563
  processor seconds; the others were v103themetest alone (722 there, before it was made cheaper), latetest's (602) and v110polishtest's (361, as it is quicker than its number said).
- **Before and after.** Every push to `main` keeps what each suite said (`results-COMMIT` in GitHub's cache), of a red run too. A worse suite is compared with that. If that push's own run is still going, it gets two minutes. Only then is the commit before built and
  run as it used to be (`tools/ci-before.sh`, tried on 5eefbaba2: it finds that commit's own red check).
- **Cached:** the packages the machines lack and NumPy, Pillow, SymPy (`tools/ci-host.sh`; each Python file's checksum is in `tools/ci-python.txt`), the compiler, and what the compiler made of unchanged files (ccache; build 767 → 170 processor seconds).
  Only `main` writes the last one for everybody; what a pull request caches only that pull request sees.
- **A newer push** to a pull request stops its older run. On `main` every push is run to its end.
- As before: `ubuntu-24.04` only, `contents: read`, no secrets, actions pinned to the same commits, nothing of CASIO's, an end for every job. v210ghfasttest checks these rules.

## 2. Why main was red there

The brief said the two pass here with the OS image. **They don't: v200fonttest and scitest each failed one check here too**, and `run.sh` said "ALL AT BASELINE". `score.py` compared only how many pass; both suites had got new checks that pass, so
one that failed was not seen. Now more failures than the baseline allows is FAIL. In the last full runs on this PC those two were the only ones on `main` that hid behind it. A branch that is being worked on now may be told so too: that is right.

| suite | what it was | what changed |
|---|---|---|
| v200fonttest | the test. The 39 pixels are the little gold cloud Great Sage rides, drawn behind a lit row's words. The words are right | the test leaves out that gold, at most 60 pixels, in that theme only |
| v110polishtest | the stand-in. CASIO's photos are in the OS image; without it two flat colours were compared, for every theme. 29 failed, 13 passed by luck | without the image these are "skipped". **public.txt goes from 1892 to 1879 passing**: those 13. With the image: 1964 of 1964 |
| scitest | the test. ION finds the new Tests for Ions first, rightly, and that moved Specific Charge from third to fourth | ION is now asked of Tests for Ions, MASS OF AN ION of Specific Charge |
| latetest | not red any more: 2839 of 2839 in the container as here | its number in public.txt |
| theme2test | two checks a theme count instructions, which GitHub's machines can't: every new theme made it red | without the counter they are "skipped" |

After that the rehearsal had one red suite left, loadertest: it reads the size limit from the workflow, and that is in `tools/ci-build.sh` now. Mended.

## 3. What a contributor reads

The first three lines say what is wrong, what the check said, and what to do. Two real ones, made by the new code:

> **Red: v200fonttest got worse**
> **What:** `colours: Great Sage: a lit row (['39 pixels are no mixture, worst 47'], ...)`
> **What to do:** `cgos/tests/run.sh --public v200fonttest` shows it on your PC. Mend it and push again. Is the new behaviour the right one? Then change the check, and say so in the pull request.

> **Red: loadertest got worse**
> **What:** `CI looks for the same number`
> **What to do:** `cgos/tests/run.sh --public loadertest` shows it on your PC. ...

It used to begin with how many suites got worse and a paragraph about skipped checks. That paragraph is at the end now, a suite's table is one line, and at most 20 lines of a suite are shown. A pull request on a red `main` that made nothing worse says "Green". A machine
that stopped says "Re-run failed jobs". Something that does not build says the compiler's first error.

## 4. When main is red twice in a row

Prints one line then, and nothing otherwise:

    gh run list -R PointOfPressure/cg100-plus -w build.yml -b main -s completed -L 2 --json conclusion,url -q 'if length==2 and all(.[]; .conclusion=="failure") then "main is red on GitHub twice in a row: \(.[0].url)" else empty end'

Not tried against GitHub; its filter was tried on made-up answers.

## Checks

- **New: v210ghfasttest, 44 checks**: the score, the plan, the page for each way a run can end, what is kept, the one line of a build that fails, the workflow's rules.
- Rehearsed in the containers: both builds with empty and with full caches, `checking` (481 s with everything to compile, 83 s after), all 14 parts, the fallback for the commit before. Every suite was as it should be there but loadertest and v110polishtest's
  number, both above; those two, v103themetest and theme2test were run there again after the changes, and pass as public.txt says.
- **`run.sh --touched`: ALL AT BASELINE**, 265 suites (v110mergetest at the second try). Its last step, the changed suites without the image, stopped v103themetest at the limit of 25 minutes: a loop over every pixel, on one processor, at low priority
  on the full PC. That loop is NumPy's now. After that v103themetest, groupstest and v210ghfasttest were run again, with the image, and v103themetest without it, on the PC and in a container. Then `main` was merged, and all of it run once more: v210codespacetest,
  new from `main`, looked for the list of packages in the workflow; it reads it from `tools/ci-host.sh` now.
- **Not rehearsed:** GitHub's own steps (cache, artifacts, conditions between jobs). actionlint is not on this PC; the file was read as YAML and by v210ghfasttest.
- No source file of the add-in changed. Nothing for a real calculator to confirm.

## When it first runs

1. The job `result` of the first push says "Green". It may build nothing before, as nothing is worse.
2. The second push: "14 parts by the seconds of an earlier run here" in the job `build`, and in `What the machine needs` nothing "from Ubuntu".
3. GitHub's cache holds 10 GB; the largest entries are the two of ccache, at most 200 MB each a push that changes code. If results of the last days go missing there, make CCACHE_MAXSIZE smaller.

Branches in other repositories: none. No notes were in the inbox.
