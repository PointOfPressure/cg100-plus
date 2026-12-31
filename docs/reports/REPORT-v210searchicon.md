# v210searchicon: Search is an icon on HOME

HOME's top bar said "[CATALOG]: Search" until three things had been opened from the search. That is gone for good; HOME has a **Search** icon instead, straight in front of the subjects.

![HOME, old and new, and the icon in every theme](../shots/v210searchicon/home.png)

**Not run on a real calculator.** Everything here is from the simulator and the emulator.

## What it does

- **Place:** after Casio's own apps, in front of the first subject (Maths, or whichever comes first; in front of Link with none ticked). Always there with the + on.
- **OK or EXE** opens what CATALOG opens. BACK comes back with Search lit; an app found there and left with HOME is lit, as from CATALOG.
- **No letter.** Maths is still ALPHA M, and every other icon keeps its letter: the count goes on as if Search weren't there.
- **Its badge place is empty.** An open book, as on the CATALOG key, was tried in two drawings: at the calculator's size it was a smudge.
- **Hiding it:** System > CG100+ > Search on HOME (On, Off), found by the search too. The icon that was lit stays lit. HOME has no way to move an icon (Notes, CAS and Question can only be switched
  on and off as well), so Search can't be moved either. When an order of one's own comes, it is one more kind of cell (`SEARCH_CELL`).
- **Six languages:** Search, Chercher, Buscar, Pesquisar, Cerca, Zoeken; the setting's name in all six.
- **The icon** (`tools/mksearch.py`) is on the grid of Casio's: 2 px navy outline, blue glass, orange handle. Looked at beside E-CON5, Maths and Biology at 1x, 3x and 4x, and in all 43 themes.

## The other "[CATALOG]: Search"

| where | what it is | |
|---|---|---|
| `catalog.c`, `title()` | beside the title of Casio's Catalog when it was opened in Calculate: CATALOG once more searches | stays |
| `popup.c`, `find_hint()` | at the top right of the subjects' lists and of Database's: CATALOG searches that list | stays |
| `onboard.c` | the tour's page of keys: "CATALOG  Search: try it now" | stays |

## The settings file

`SI_SEARCHES`, the counter, is no longer read or written, but keeps its place, so files from before load as they did. The new setting is behind it, and 0 is On: an older file has the icon.
A file with no such setting stays as short as it was.

## Found on the way

"Further Maths" is a little wider than its cell. Moving to or from the icon beside it cut the F. The icons beside it now leave the edges of the names' row alone.

## Measured

| instructions, simulator | before | now |
|---|---|---|
| HOME opened, a new CG100+ | 2,479,214 | 2,457,956 |
| one arrow key at the top | 304,660 | 304,633 |
| one arrow key at the subjects | 247,636 to 249,439 | 186,723 to 203,710 |

With the + off HOME is Casio's to the pixel (compared with the build before at five places, and by the suites).

## Tests

New: `v210searchicontest.py` (156 checks: the place, the keys, moving, the setting, hiding, old settings files, languages, themes, the + off).

Changed because HOME has one more icon, each frame looked at before it was recorded:

- **Frames:** `gcseboardtest` home and home_oled (Search before Biology, one row further down), `v110polishtest` app-coming* (Search behind the dialog) and exit* (only the scrollbar, a little shorter),
  `v1giactest` / `v1hwtest` exit-first-exe and off-on (only the scrollbar), `opt1test` five searches starting "CH" (only the scrollbar: "Search on HOME" is one more row).
- **Keys on the way to an icon or a row:** `v200kinfixtest`, `critsubjectsfixtest`, `v201homekeystest`, `v210notestest`, `onbtest`. `v210findittest` checked the words in the top bar and now checks
  that they never come.
- **`v210bigsearchtest`:** the longest French list may be 138 rows, was 137: the setting's row.
- **`v210perftest`, memory in the search:** 2,548.1 KB, was 2,553.9. The 5.8 KB are the icon's picture unpacked (46 x 128 bytes and a header), as every icon of HOME takes.
  `main` alone is at 2,523.3 KB today, 30.6 under its own number and just inside the 32 KB allowed; this branch at 2,517.6. Only the icon's part was taken off the number, so what `main` lost still
  shows, and the next 1.5 KB will turn this check red. Where the 30.6 KB went was not looked for.

Better than their baselines, and recorded: `crithomefixtest` 248, `v200onbtest` 411, `resetalltest` 247, `opt1test` 409. `public.txt` has the new suite and these.

The calculator's build: no errors; the core is 1,261,128 bytes. The result of `run.sh --touched` on the last commit is in the message that hands this over.

There were no notes in the inbox.

