# V200PRIDE: the LGBTQ+ themes

**In short:** Display Settings > Theme has one new row, LGBTQ+, that opens a list of its own. In it are Femboy, Femboy Dark, Gay and Gay Dark, and ten new
themes: Trans, Lesbian, Bi, Nonbinary and Pride, each light and dark. **Nothing here has run on a real calculator yet**; the checks for one are at the end.

Pictures: [the ten: HOME, Calculate, Question](../shots/v200pride/themes.png), [the section](../shots/v200pride/section.png),
[more screens](../shots/v200pride/screens.png), [switching off](../shots/v200pride/power-off.png). The first one went to the private channel. They show the bars as they were first.

## Later: plain bars (26 Dec 2026)

The blended bars were ugly: neighbouring flag colours mix into brown and grey. None of the ten has a gradient now. This part replaces what "The ten themes" below says of the bars.

- **Bars:** one colour each: Trans the flag's blue, Lesbian its deep rose, Bi its blue, Nonbinary its black, Pride a dark ink. The dark themes have a darker one.
- **The flag:** its real colours, unblended, in two rows along the bottom of the status bar (a third would touch the bar's icons). The tab bar has none, as the open tab cut the flag into bits.
- **The lit row** is another of the flag's colours: Trans a rose (dark: the pink), Lesbian a burnt orange (dark: the pink), Bi the magenta, Nonbinary the purple (dark: the yellow), Pride the violet (dark: the orange). Pages are paler, or darker, so that text stands out.
- Femboy, Femboy (Gay) and Syrup keep their bars.
- `v200pridetest.py` checks that each bar is one colour and that the flag is whole.

## Later: Nonbinary is the flag from top to bottom (27 Dec 2026)

- **The screen is the flag's four stripes in order:** a yellow status bar, a white page, a purple lit row and a black tab bar. The dark one has a near-black page, and its tab
  bar is a dark purple grey with the open tab purple. This replaces what the parts above and below say of Nonbinary's bars, page and lit row.
- **No stripes on the bar's edge**, as the bars are stripes themselves. The mark at the bar's end is the flag, small.
- **The icons** are purple with the flag's yellow. In the dark theme they were orange and red before; they are now the flag's own yellow and white.
- A theme can have a tab bar of another colour than its status bar (`bar2` in theme.c). Only these two do.
- `v200pridetest.py` checks the two themes on their own: no stripes on the edge row, yellow above the page, and a dark bottom bar with text at a contrast of 4.5 or more.

## The section

- **What was wrong:** the four themes stood in one long list, and ten more would have made it 43 rows.
- **The row** is over Syrup, which stays last. It has the rainbow flag as its picture and a chevron. OK, EXE or RIGHT opens it; moving in it shows each theme at
  once, OK or EXE keeps one, BACK or LEFT goes back to the row with the theme as it was.
- **A theme of it in use:** the row has Casio's check, and the picker opens inside the section on that theme.
- **Search on HOME** finds each by its name (with or without "theme"), and the section by PRIDE, LGBT, LGBTQ and RAINBOW. BI and TRANS are also the start of
  binomial and transformations: alone, their theme is the last row in view, so no tool moves from the top; "bi theme" opens Bi first.
- **Other places that list themes.** The welcome tour's choice of theme is the same picker, so it has the section too. My Theme's "start from" pop-up is left as one flat list: it
  is a plain pop-up of names, where a second level would only be longer.

## The ten themes

| | bars | page, lit row | at the bar's end |
|---|---|---|---|
| Trans | the flag's own pastels, dark text | pale blue, raspberry | the transgender sign |
| Lesbian | orange to rose | cream, dark rose | a flower |
| Bi | pink, purple, blue | pale lavender, blue | two crossed hearts |
| Nonbinary | yellow, white, purple, dark text | pale yellow, near-black with yellow text | the nonbinary sign |
| Pride | the rainbow, deepened | white, purple | a rainbow |

- The dark ones have the same bars, darker, on navy, wine, deep blue, charcoal and black.
- **The flags' colours** were checked against published palettes. For the Lesbian flag's fourth stripe sources give D362A4 or D162A4; the first is used.
- **The bars** are drawn by Femboy's gradient code, now from a list of up to six colours. White text needs darker colours than most flags have, so the
  flag's real stripes are on the bar's edge, two pixels high. Trans and Nonbinary's light bars are the flag itself and have a thin line there instead.
- **The extras** are that small mark, on the bar alone and not where a screen or the busy ring has something, and the power-off style Theme, whose sun is the flag.
- **Colour-blind-safe graph colours** are made for each by tools/cbpalette.py, the icons by cgos/tools/iconpal.py.
- **Cost:** CGOS.g3a is 4,780 bytes longer than main's was (1,941,320 before the last merge; the limit is 2,097,152), the parts are the same to 16 bytes, and 928 bytes of static RAM. Changing screens takes 7 to 10 %
  more instructions a frame than Amber, as Femboy does (8 %); Femboy's and Gay's own went up by 0.5 %.

**Found and mended on the way:** the flag's edge ran into tab separators, the Periodic Table's signs and Python's row of characters (it now stops beside a line, and the bottom bar
has it only under tabs); the greyed-out sign on that page's bar was too faint on the brighter flags (the bar is darker there); two shades of Nonbinary Dark's icons were nearly the same; a letter in HOME's search took longer, as the themes were counted again for every row (now 0.2 % over main's); Bi's first mark, two moons, looked like an X.

**Left as it is:** a 3D graph and the pictures of its line types keep the colours the graph has, in these themes as in every other.

## Femboy, Gay and saved settings

- Femboy, Femboy Dark, Gay, Gay Dark and Syrup are pixel for pixel main's on 29 screens each, among them HOME, graphs, forms, switching off and Full Screen; the other themes on 8 or more.
- The new themes are numbers 32 to 41, after every older one. Files saved by main with each of those five and with an own theme open the same and are not rewritten.
  A file written by CG100+ 1.0.2 with Femboy (tests/v102_femboy.cfg) is still Femboy.

## Checks

- **New: tests/v200pridetest.py, 417 checks:** numbers, contrasts, the bars, marks and edges, the section key by key, search, 1.0.2's file, the power-off picture, nothing of it with the + off.
- Text is 4.5:1 or better on the page, the lit row and every colour of the bars; the lit row, icons and graph colours 3:1. Each theme is at least 40 from every other by v103theme2test's measure.
- The older theme suites go over the new themes too (themetest, theme2test, v103theme2test, v110polishtest, v200dimtest, v200carettest have more checks than before). Those that walked the old list
  were changed to the new one; opt1test has two new screens recorded, the theme list and the search after typing BI.
- Every kind of screen in the brief was looked at in all ten.
- **Inbox:** no notes came. **Other repositories:** none touched.

## On a real calculator

- The ten themes on the real screen: the bars' steps, the two-pixel flag edge, the pale bar of Trans and the yellow one of Nonbinary in daylight.
- Moving down the section with DOWN held: each theme shows without tearing.
- Switching off with the style Theme in Trans and in Pride.
