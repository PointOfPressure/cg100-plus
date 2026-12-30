# v210cubin: the loader 2.1 needs, called cu.bin; CG100+ without it; other add-in menus

Branch `v210cubin` in cu-loader, the installer and cg100-addins. Nothing was flashed, sent, pushed or released. **No real calculator has run any of this.**

## What changes for a person

1. **Shortcut Keys and fx-CG50 add-ins can work.** The app still had the loader and OS images of 2.0.0, so both would have been dead in 2.1. It has the new ones now.
2. **Our loader is called `cu.bin`.** A copy called `mpm.bin` goes on beside it. Nobody has to do anything.
3. **No OS write is asked for.** Every calculator that is jailbroken today goes on working after an update that copies files only.
4. **CG100+ started by something that can't run it says so.** One plain page: "CG100+ needs Casio Unlocked", where to get it, any key goes back. It used to crash.
5. **It is no block.** Another menu that starts CG100+ properly goes on doing so. MPM 1.1 does, in the emulator.
6. **The app sees another add-in menu** and says so in one line: ours takes its place, its add-ins stay. Its file is kept as `mpm.bin.bak`, and never written over another person's file kept there before.
7. **Games and apps copies nothing onto such a calculator** before Get CG100+, because it couldn't start there.
8. **Games and apps has "fx-CG50 add-ins"**: 61 KB, Beta, not ticked. With it the menu starts add-ins made for the fx-CG50.

![The page](../shots/v210cubin/needs-casio-unlocked.png)

## New files on an old OS image

| | only the files are new | OS image new too |
|---|---|---|
| Add-in menu, CG100+, Start in CG100+ | works | works |
| Shortcut Keys: TOOLS opens CG100+, the Exit Key | works | works |
| Shortcut Keys: CATALOG or VARIABLE opens it | row hidden | works |
| fx-CG50 add-ins | work | work |
| `cu.bin` without `mpm.bin` | **no menu** | works |

I went through all reports for 2.1. Only Shortcut Keys and the fx-CG50 add-ins need anything besides CG100+'s own files.

## Why both names are always written

The app can't see which OS image is on a calculator in USB Flash. With `cu.bin` alone, a calculator with an older image would have no menu. Two copies cost 16 KB and can't go wrong that way.
`mpm.bin` can go once nobody has an image from before 2.1.

- The new image takes `cu.bin` if it is whole, else `mpm.bin`, with the same checks as before. If neither is whole, it is Casio's HOME, as today.
- A loader now says its version. The app never puts an older one over or beside a newer one.
- **Rule for later:** `cgplus.json` must never name a loader from 2.1.0 or later under "replaces". An app before 2.1 would then renew `mpm.bin` and leave an older `cu.bin` in charge. `tools/cgplus-list.py` says so.

## What is proven, and how

| Check | Result |
|---|---|
| cu-loader, all its tests, on 02.00 and 02.20: each name alone, both, one broken, both broken, somebody else's file, none, DEL held | 8 of 8 groups |
| Every loader ever shipped still starts CG100+; six made-up ways that can't work get the page (`packcoreemutest`) | 118 of 118 |
| Shortcut Keys on Casio's OS with the new loader and image, and with older ones (`v210keysemutest`) | 96 of 96 |
| Starting, ON, cut and damaged files with the new loader and image (`v200boottest`) | 177 of 177 |
| An fx-CG50 add-in under the new loader (`v210cg50test`) | 70 of 70 |
| Installer selftest: Linux / the Windows program under Wine | 525 of 525 / 520 of 520 |
| Packets for every OS image against the Python tool | the same bytes for all nine |
| Getting Casio's OS (`os-checks.py`) | 17 of 17 |
| The real window against made-up calculators: first install on 876 and 875, updates from 1.0.2 and 2.0.2, both sizes, cut-off write, rescue, another menu | passed |
| The same with made-up files, as the public source runs it | passed: 518 selftest checks, 50 in the window |
| Apps 2.0.3 and 2.0.4 on a calculator with 2.1's files (`cu.bin` alone and both, 4.7 and 15 MB) | no harm in 8 of 8 cases each |
| Error pages at 9 window sizes | every word fits: 46 pages, 414 of 414 |
| Trial downloads in `dist.test` | built, both tested, nothing of CASIO's inside: Linux 17.0 MB, Windows 20.0 MB |

- An update from 2.0.4 is the one from 2.0.2: the same loader and OS image.
- With `cu.bin` alone, apps 2.0.3 and 2.0.4 may offer the OS write again on 4.7 MB. It then ends with a calculator that works. With both names they don't.
- **The page was never seen with a real other menu.** MPM 1.1 starts CG100+, and with 1.0 I didn't get as far as starting an add-in on 02.20. It was seen with made-up loaders and with Casio's own way of starting an add-in.

- Not run: `drive-test.py`, the test with a virtual USB drive. It needs administrator rights.
- The error pages failed once: on the busy PC three windows of nine weren't drawn. The run in the table is a whole new one.
- One of CG100+'s suites (`v200catbacktest`) counted one key as two: its clock has whole milliseconds, and one began in between. The screen has the key once. The test is mended, not CG100+.
- The README in these trial downloads still says 2.0.4. The text says 2.1.0 now, for the next build.

**Mended on the way:** ticks that come by themselves didn't count the room for the add-in menu, so a nearly full calculator could have been asked for more than it has.

## To try on the 876 before the release: one OS write in all

Together with the list in REPORT-v210app.md, in this order. Send `casio-unlocked.log` each time.

1. **Steps 1 to 3 of that list** (no OS write). After step 1 the calculator has `cu.bin` and `mpm.bin`, on its old image. TOOLS opens the menu, CG100+ starts.
2. **System > CG100+ > Shortcut Keys:** TOOLS Key to CG100+, Exit Key to SHIFT HOME. There is no Extra Key row yet. TOOLS on Casio's HOME opens CG100+, held it is the menu.
3. **An fx-CG50 add-in:** tick it in Games and apps, copy an add-in of your own beside it, open it from the menu. HOME has to get out.
4. **Step 4 of that list: Get CG100+ all the way. This is the one OS write.** Then: TOOLS, the Extra Key on CATALOG, ON with Start in CG100+, and DEL held at ON for Casio's HOME.
5. **The new name:** in USB Flash delete `mpm.bin` and leave `cu.bin`. TOOLS still opens the menu. Plug in again: the app offers to put it right.

If someone with another add-in menu offers: copy CG100+ onto it. It has to start, or show the page.

## What a release has to do

1. **Merge `v210cubin` in all three repositories.** cu-loader's has `v210keys` and `v210cg50` in it; the installer's is on top of `v210app`.
2. **Loader and images:** cu-loader's `build/` into the installer's `ref/cu/`, then `tools/pack-payload.sh loader` and `os`. They are in the branch already; do this only if the loader changes again.
3. **CG100+ 2.1 into the app:** `tools/pack-payload.sh cgplus BUILD DATE NEWS...`, as in REPORT-v210app.md. The app still holds 2.0.0.
4. **The app out before or together with CG100+ 2.1.** An app before 2.1 puts the new loader on as `mpm.bin` only: that works too.
5. **`CG50.g3a`** is built from this branch. If `cg50/` changes, pack it again.
6. **The site:** the words about `mpm.bin` are changed on the installer's branch.
7. **cg100-sdk:** `lib/` changed in comments only ("MPM" to "the loader"). Copy it over when convenient.

## Good to know

- The word MPM is gone where it meant our loader. 'MPM0' stays: add-ins look for it. Credit to Lephenixnoir for gint and the fxSDK stays.
- Exam Mode wasn't touched. Its checks pass as they are.
- Older loaders in `ref/cu/2.0.4/` and `1.0.2/`.
- Inbox: no notes came.

## For Criftal

Nothing.
