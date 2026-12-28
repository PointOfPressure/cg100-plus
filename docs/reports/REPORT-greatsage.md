# GREATSAGE: a theme for Criftal, Great Sage by 悟空

A theme for Criftal, offered by PointOfPressure as thanks for the work on CG100+, as Syrup was for OverheatedSyrup. It is there for everyone.

**In short:** Display Settings > Theme has one new row, the last of the dark themes: Great Sage by 悟空 (Wukong's name in its two characters), number 42. It is
Sun Wukong in the armour he gets back at the end of his journey: red, gold and dark blue, with his silhouette behind HOME.
**Nothing here has run on a real calculator yet**; the checks for one are at the end.

Pictures: [HOME at night, by day and in the blaze, and six more screens](../shots/greatsage/screens.png), [the start](../shots/greatsage/start.png),
[the scenes on HOME](../shots/greatsage/scenes.png). All from the simulator.

## The theme

- **Colours.** Dark blue page (`0A1030`), gold text, red lit rows (`B0141E`), bars of a lighter blue under his gold mail. The icons are gold and red with blue in them. Text is 4.5:1 or
  better on the page, the bars and the lit row; it is 59.9 from the nearest other theme by v103theme2test's measure (40 is the least).
- **It is not built on Syrup** or Femboy: everything of its own is in `src/greatsage.c`.
- **The picture behind HOME** is drawn from 329 points (`tools/mkgreatsage.py` makes `greatsage_art.h`), a row at a time, on the way to the display. VRAM, keys and answers are as in every
  other theme. It is only where the page is empty, and dim: names can be read at 4.5:1 on over 97 % of it.
- **Gold edges** on the bars and on what is lit. None over the Periodic Table's lower bar, which has a line of its own there.
- **Start-up > Great Sage** is only listed in this theme. Choosing the theme sets it where Start-up was Your Screen (no animation); any other choice stays, and it can be changed as before.
  In another theme it is as Your Screen.

## What is hidden in it

1. The picture has the moon at night and a red sun from 6 to 18 o'clock.
2. Up, up, down, down, left, right, left, right on HOME: his golden gaze goes over the picture and it stays in the blaze; again: back.
3. Each app you open plucks a hair: back on HOME it goes up in smoke and one more small monkey stands on the hills, up to four.
4. HOME left alone: he blinks (2.5 s), the wind goes through his cloak (3.4 s), and once a visit one of him rides by on the somersault cloud (7 s). Then nothing more until a key.
5. His eyes follow the lit cell.
6. One start in four, the cloud rider comes by before HOME opens.
7. The start: a needle grows to the staff, the staff is two and they part the dark, his eyes open.
8. The mark in the status bar's corner is one of his seventy-two changes: another each 72 keys, eight in all (the crown, a gourd, a peach, a cloud, the staff, a sparrow, the temple, a fish).
9. CRIFTAL is carved in the mountain that is Buddha's hand, where Wukong once left his own name.
10. The banner says 齐天大圣, the Great Sage Equal to Heaven.
11. One of five lines in the status bar at the start.
12. The cursor is his staff, a lit row has the cloud after its name, and HOME's lit cell a ruyi's head and one of his hairs.

The scenes and the start follow Animations: off, there are none. Any key ends one and does what it always does.

## Cost

- **CGOS.g3a is 2,092,248 bytes: 4,904 left of the 2,097,152 that fit**, on main with v210newcore (15374642), which is 2,084,652 by its report: the theme takes about 7,600. On the main before
  that only 500 were left: how well the core packs moves by thousands. The theme's points, forms and letters are kept deflated with the texts. **Whoever adds much to the core next has to make
  room first**: #185 (the forms' engine in a part of its own) gives back about 50 KB. ROM_K is as it was.
- The finished picture is kept while HOME needs it (175 KB of the heap, given back to an app that finds no memory: `theme_give`), and a row is only made
  again when something in it changed. With that, filling solid stretches at once and skipping what is not in a row, a frame costs 1.56 million instructions
  when screens are switched (it was 6.73 million; Pride Dark 1.0) and typing costs about what it does in other themes. theme2test has a limit of its own for this theme (1.65 million).
  Not timed on a calculator.

## Changed outside its own files

- `home.c`: HOME's wait for a key ends for a scene's next step too, and still looks at the cable. In other themes it is the wait it was.
- `sim.c`: a theme's name with a character of ours is written with escapes, as in the source.
- `menuanim.c`: only in this theme, HOME's glide allows for his eyes and a new hair, and a lit box's gold edge counts as part of it.
- `mkchars.py`: 悟 and 空.
- v103themetest and v110polishtest allow for the gold edge, as they do for the flags' edges; v200hometiletest looks at this theme without the picture; v103theme2test, theme2test and v200pridetest know the new row.

## Checks

- **New: tests/greatsagetest.py, 65 checks:** the number, colours and contrasts, the picture and what can be read on it, the glide on HOME, the scenes and that they end, the start, the picker.
- **All of these were run without CASIO's OS image**, in the simulator. No more fail than tests/public.txt says, but for theme2test and v110polishtest, below: themetest, theme2test, v103themetest,
  v103theme2test, femboytest, v110polishtest, v200syruptest, v200pridetest, v200dimtest, v200carettest, v200animtest, v200animalltest, v200hometiletest, v200onbtest, v200charstest, v110mythemetest,
  homes4test, homesearchtest, crithomefixtest, v210landtest, sizetest.
- **theme2test has two failures more there (84), v110polishtest one (72)**, and public.txt says so now. They are this theme's own rows of checks that fail for every theme without the counter of
  instructions and CASIO's photos: "instructions a frame" twice, "an element's photo behind Tools" once. **27 Dec, with the OS image: all pass**, after the picture was made cheaper (above).
- `baseline.txt` has only the new suite. The others have more checks now, but how many pass with the OS image is not known here.
- These ran on main 6a25f585. After merging 15374642: both builds, greatsagetest, themetest, v103theme2test, crithomefixtest, sizetest, v200langtexttest and v210newcoretest again, as they should be.
- latetest: 2809 of 2810. "No pointer into a pack that goes is kept outside its files" fails on main (6a25f585) in the same way here.
- 220 screens in ten other themes are pixel for pixel those of a main of a few days before (776e7100), half of them in Full Screen.
- **To do where the OS image is:** the full run; `opt1test` has the theme list recorded, which has a row more now (look at it, then `--update`); `langpack.py --check` (the theme's texts are in
  `lang/same.txt`: they stay English); the suites that count instructions a frame.
- Found by the suites and mended: HOME's selector jumped down instead of gliding, as his eyes moved too; the mail ran under the busy ring; it was too bright beside a dimmed icon.

## On a real calculator

- HOME's picture on the real screen, day and night: is it calm enough behind the names?
- Moving on HOME with an arrow held, and the wind and the cloud: do they keep up? (Only what changes is drawn again.)
- The start after AC/ON, and a key pressed in the middle of it.
- The bars' mail in daylight.
