# Animations in CG100+

Everything here is in System > Display Settings. Search on HOME finds it too: "animation", "effect", "power-off".

## Menus

There are two settings. Until version 2.0.0 they were one, Menu Animations: Off there is both Off now, a style is that style and Selector
Animation On, so nothing looks different after the update.

- **Opening Animations** says how one screen turns into the next: Slide (as it starts), Fade, Zoom, Push, CRT or Off. Apps, pages,
  menus, tabs and popups, whichever key it was, and a change of theme. What you type is there at once, and so are a graph's zoom, trace
  and scroll, undo, DEL and AC.
- **Selector Animation** (On as it starts) is for what is lit: HOME's tile, a list's row, a tab, a button, a cell, a switch's knob. It glides
  to its new place and stops there, and lists and HOME scroll row by row. From a list's last row to its first, and to the next screenful,
  the page is there at once.

**Animation Speed** is Fast, Normal or Relaxed, for both; the row is there while one of them is on. An animation never holds you up: press
the next key and it ends at once. Battery Saver and the + switched off show none at all.

## Long names

A name or a line that is too long for its row ends in `···`. Stay on it: after 0.4 s it slides past, to its end, waits there for a second and
starts again, three times. The title of a page does it once, when the page opens. Any key puts it back and is acted on at once. With Selector
Animation off, or with Battery Saver, it shows its end after a second instead of sliding. A row that fits never moves.

## The typing cursor

**Cursor** has a page of its own, with a line that types by itself and shows what you choose. Search on HOME: "cursor", "caret",
"smooth", "typing".

- **Smooth Cursor**: Slow, Medium (as it starts), Fast or Off. The cursor glides to its new place. What you type is on the
  screen at once, only the cursor follows, and the next key never waits for it.
- **Blink**: Casio (on and off), Fade (as it starts), Pulse (never quite gone) or Solid. Solid needs the least power.
- **Shape**: Casio, Thin, Block, Outline or Underline. Before a fraction, a root or a power, Block, Outline and Underline are
  Casio's bar, and inserting (SHIFT DEL) and selecting keep Casio's marks.

With Battery Saver the cursor doesn't glide or fade. Solid and the shapes stay.

## Switching off and on

**Power-off** has a **Style** (what is shown) and an **Effect** (how it goes to black). A small picture under the two shows
the choice, and it plays when you pick it.

- Styles: CG100+, Your Screen (the quickest: what you were doing goes to black), Name (your User Name, when one is set: its first
  letter big, the name beside it), Your Own File, Casio, Off.
- Effects: CRT closes the picture as an old television does, to a line and then a dot that lingers, in the theme's colour (CG100+'s own
  picture keeps its red). Fade goes to black.

A long name gets smaller; when that isn't enough, only its first word is shown.

**Start-up Animation** starts as Your Screen (no animation): the screen you left is there at once. The others are CG100+ (its
picture comes on as an old television does, then your screen), Fade, CRT (the one of Power-off, backwards) and Your Own File. Any key ends an animation. Your Screen needs no file, here or in Power-off.

## Your Own File

You need a computer with Python 3 and Pillow (`pip install pillow`), and `mkanim.py` from `cgos/tools/`.

    python3 mkanim.py my.gif POWEROFF.CGA            a GIF, at its own speed
    python3 mkanim.py pictures/ STARTUP.CGA --fps 25   a folder of pictures, in the order of their names
    python3 mkanim.py photo.png POWEROFF.CGA --fit   one picture, made to fill the screen

1. Make the file. For switching off it must be called `POWEROFF.CGA`, for switching on `STARTUP.CGA`.
2. Copy it into the `My files` folder on the calculator.
3. Choose Your Own File: in Power-off > Style, or in Start-up Animation. Without the file a message says what is missing, and
   the setting stays as it was.

The screen is 396 x 224 pixels. A smaller picture is shown in the middle, on black. An animation can be 2 seconds long and
its file 400 KB at most. When the file is too big, use fewer pictures (`--fps 15`), a smaller size or plainer colours.

A file that is damaged, cut short or too big is refused with a message when you choose it. If it goes wrong later, CG100+'s
own animation plays instead: switching off and on always works.

After its last picture, a power-off animation goes to black with the chosen Effect. When the calculator is switched off
outside CG100+ (it needs the Casio Unlocked OS image), only the last picture is shown, then the Effect.
