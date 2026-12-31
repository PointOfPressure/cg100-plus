# V210UNCARD: the tile menus are out

**What you see now**

1. Geometry is Casio's app again: its empty start screen, its lists in TOOLS, its measurement box. The status bar says what to do next ("Triangle: put a corner") and how long the line is.
2. Financial is Casio's list and Casio's form again, letters, rows and tabs as on OS 02.20, with a few grey words at the right: "Loan payments", "Number of payments", "Start amount, you pay".
3. What the tiles could do and Casio's screens can't is in Financial's TOOLS: Show Working, Answer in Words, Year by Year, Input Descriptions, What Is This?

**What is still weak**

- A compound interest question starts with "Solve for: n", as on the OS. The tiles started with the end amount. Someone new has to turn it to FV first.
- 2000 typed as the start amount is "you get", as on the OS. The tiles made it "you pay" without asking. Now it takes a minus, or LEFT on the row; the row says which it is.
- Dates are typed month first again, in Casio's dialog. Days above 12 in the month row are refused; 5 and 6 the wrong way round are not. Answer in Words says the day and the month by name.
- French, Spanish and Italian words are longer: on some rows the grey words are left out for want of room, and beside an answer of ten characters "you get" is missing. TOOLS has them.
- "Press [TOOLS]" stays at the bottom of Geometry while a tool is on. That is Casio's.
- Triangle, Isosceles, Rectangle and Square no longer show their width and height while they are drawn: the sentence fills the bar.
- **None of this has run on a real calculator.** The simulator has, and the builds are made; the emulator ran what the suites below say.

Pictures: `docs/shots/v210uncard/` (before | after | Casio's with the + off).

## 1. Geometry (geometry.png)

- **Was:** a question with five tiles at the start, a TOOLS page of 15 tiles under five tabs, a bar of keys, squared paper, a strip with four boxes for the measurements.
- **Now:** every branch of it is gone from `geom.c`, and `geom_box.inc` with it. Start, TOOLS and all ten of its lists are the OS's to the pixel, with the + on. Every row opens what it opens with the + off.
- **Kept, in the status bar only:** the next step of each of the 13 drawing tools, the size at the bar's end where it fits (length, radius, slope), and in the measurement box what is measured ("Segment AB: Length"). The exact value (6√5/5) stays in Casio's box, as before the tiles.
- **Tools that only ours had:** none needs a row. Drag is Casio's x key, the grid and the window are in Casio's Settings and View.
- **Gone with the tiles:** the four values of a segment side by side (Casio shows one, the arrow beside it has the others), the squared paper at the start (Settings has the grid), the blue lit figure.
- **Also mended:** in the other five languages the step said "1st", "2nd" and "put it" in English. They are whole sentences now.

## 2. Financial (financial.png, financial-tools.png)

- **Was:** nine tiles, a form in rounded boxes, an answer page, a bar of keys.
- **Now:** Casio's list, form, graphs and tables. The grey words are drawn only where Casio's row has room, and never over a pixel of Casio's.

| the tiles had | where it is now |
|---|---|
| plain names for the nine calculations | grey words in the list where Casio's name doesn't say it; the search shows both ("Loan Payments  Amortization") |
| plain names for the rows | grey words beside the rows |
| you pay / you get | in the same grey words; LEFT on the lit amount turns it round, and the row shows "<" |
| the answer to two places, in a sentence | TOOLS > Answer in Words |
| "you get 251.02 more than you pay" | TOOLS > Answer in Words |
| dates with the day's name | TOOLS > Answer in Words |
| Working | TOOLS > Show Working |
| the bars | TOOLS > Year by Year, on a tab of Casio's |
| "Fill in this row first" | the same message, once a row; the same key again takes it as 0 |
| "Find this" with VARIABLE | Casio's Solve for; VARIABLE opens the variables, as on the OS |
| one line about the lit tile | TOOLS > What Is This? (what it is, when a question needs it, an example); on the form also Input Descriptions |
| the number opens the tile | with Menu Numbers on |
| **lost:** a minus put in by itself, day first in dates, the end amount wanted at first | see "still weak" |

- **Form view:** What Is This? and Input Descriptions are v210formlook's (its branch is merged here), not a copy. Year by Year is a graph in Casio's frame.
- **A wrong word mended:** the straight line answer said "Loses each year: 1166.67" when the first year had seven months. It says "Loses in year 1: 1166.67" and gives the year that was asked beside it.
- **Languages:** the letters of the rows are the OS's in every language: the Dutch row SI had turned into "ER" and is SI again, and the French and Italian date and bond rows keep the letters the OS gives them.

## 3. cards.c

`cards.c`, `cards.h`, `fin_cards.inc` and `geom_box.inc` are gone, with what `popup.c`, `conic.c` and `menuanim.c` had for them. Nothing else used them: the numbers on the full-screen menus are a setting's (Menu Numbers) and stay.

| bytes | before | after | |
|---|---|---|---|
| CGAPPS.CGP | 127,976 | 115,048 | **12,928 less** |
| the core, CGOS.g3a | 1,263,092 | 1,262,460 | **632 less** |
| each language file (French) | 541,024 | 542,716 | 1,692 more: the new texts |

Both were built from the same main and v210formlook, with and without this job. After v210formlook's last commit came in, and with the main of 31 Dec 16:48 (fonts, looks, formula sheets) merged, this branch's files are 115,456 and 1,277,780: the growth is main's.

**A fault it brought to light:** with Menu Animations on, a list that scrolls and ends in a cut row pulled its tabs up with it. Financial's list does that. `menuanim.c` now looks first for a list without what stands still under it.

## 4. Credits

The README's line for Kin1009 names the numbers on the menus in place of the work on Geometry and Financial. All the rest of it stands. `REPORT-v200kin173.md` has a line that points here; its two pictures of the tiles are gone.

## 5. What else v200kin173 changed that a user sees: Sayer decides

| | what | picture | now |
|---|---|---|---|
| a | Numbers in front of the rows of the full-screen menus (Equation, Distribution, Inequality, Database, Conic Graphs, Prob Sim, the sciences); a number opens its row | kin173-numbers.png | a setting since v200menunum: System > CG100+ > Menu Numbers, off at first. Financial's list follows it too |
| b | Two themes, Gay and Gay Dark | kin173-themes.png | in the theme list, near its end |
| c | HOME stays behind its search after CATALOG was used inside an app; it was black before | kin173-search.png | a mended fault; Casio has no such search |
| d | Without CGAPPS.CGP, Geometry and Financial say "It isn't installed", with the + off too, and the search leaves Financial's calculations out | none: words only | needed as long as the two apps are a file of their own |

## How it was checked

| suite | checks | |
|---|---|---|
| v210uncardtest | **496, new** | the grey words cover no pixel of Casio's (22 screens in six languages); no English word of ours in the other five; Year by Year and the examples of What Is This? against sums made in the test; the forgotten row; LEFT; the scroll; no tile left in the source |
| v1fintest | 2266 of 2278, was 2231 of 2243 | the tiles' cases with Casio's keys, and 35 more. The 12 are frames of the OS known before |
| v200geomboxtest | 235, was 161 | every row of every list of TOOLS against the + off, pixel by pixel |
| v200kin173test | 225, as before | 144 random calculations: the + on, the + off and the Answer in Words agree |
| v200uxtasktest | 101, was 100 | Loan payments takes 5 keys, as on Casio's OS; it was 2 |
| v200animtest, v200carettest, v101geom3test, v110audituitest, v200langtest, gcseboardtest, critdatafixtest, latetest | as before | keys through the tiles changed to Casio's, no case dropped |

- **All themes:** every screen of Financial and Geometry in the two suites, in every theme, for colours that can't be read; four of them looked at (themes.png). Six languages looked at (languages.png).
- **Builds:** `./build.sh cgos`, `tools/build-giac.sh`, `tools/build-codemap-test.sh` and `hwbig`, 0 errors.
- **Speed** on the emulated calculator (v103perftest): DOWN in Financial's list 16 ms, as in the tiles. Opening a form and DOWN in it take 16 ms; in the tiles' form it was 12. The recorded times are the new screens'.
- **The first `--touched` run was red.** Mine, all mended: the French and Italian letters above; and tests that still pressed the tiles' keys (menunumtest, v200keyreptest, v200hometiletest, v103perftest) or named cards.c (groupstest). The rest was v210formlook's and is mended there.
- **Two tests changed that aren't about the tiles:** v200langtexttest no longer counts the spaces at the end of a text as text (CASIO's Portuguese "Fluxo Caixa" has seven). v200realtest pressed BACK twice, the second while a setting was being saved: that BACK stayed in the OS's key buffer, and with this build's timing the Add-ins page took it later and went on to HOME. The test waits for the save now. A BACK pressed at that moment on a calculator can do the same; that is as it was, and I didn't change it.
- **The last run,** `tests/run.sh --touched`: ALL AT BASELINE, all 338 suites (31 Dec, on this branch with v210formlook's last commit in it).

## Inbox

The note of 30 Dec 21:20 (run beside v210formlook, its form view only once it is committed, no close letters of our own): done so. `osfont.c`, `x_eqx.c` and `formio` were not touched.

## Landing

The main of 31 Dec 16:48 is merged in: v210formlook, look31, v210fonts-private and v210lookall. What the last two had changed in the tiles went with them; Financial and Geometry take the fonts chosen in Display Settings (looked at: every place on Smooth, in English, French and Portuguese).
